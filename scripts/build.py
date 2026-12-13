#!/usr/bin/env python3
"""Build the one-theme car app from pinned idv7lol source; publish no files on failure."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = 'https://github.com/ALMSTRA/idv7lol.git'
TAG = 'v0.2.0-beta.7'
COMMIT = '00d276e40a2bbe6bbd36901ea76dc64b71597eab'
APP_ID = 'idv7lol'  # retain the renderer owner and BMW app identity
TITLE = 'M Performance Diesel'
VERSION = '1.0.2'
DESCRIPTION = 'M Performance Diesel cluster for BMW G31 LCI 520d B47 (190 PS).'

def run(*args, cwd):
    print('+', ' '.join(map(str, args)), flush=True)
    exe = shutil.which(str(args[0])) or str(args[0])
    subprocess.run([exe, *map(str, args[1:])], cwd=cwd, check=True)

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

def copytree_replace(src, dest):
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream-dir', type=Path, help='Use a clean checkout of the pinned upstream commit, copied into a temporary directory.')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='rbt-cluster-') as tmp:
        work = Path(tmp) / 'upstream'
        if args.upstream_dir:
            src = args.upstream_dir.resolve()
            sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=src, text=True).strip()
            if sha != COMMIT:
                raise SystemExit('Wrong upstream commit: '+sha)
            if subprocess.check_output(['git','status','--porcelain'], cwd=src, text=True).strip():
                raise SystemExit('Use a clean upstream checkout.')
            shutil.copytree(src, work, ignore=shutil.ignore_patterns('node_modules','.git','dist'))
        else:
            run('git','clone','--depth','1','--branch',TAG,UPSTREAM,work,cwd=Path(tmp))
            sha = subprocess.check_output(['git','rev-parse','HEAD'], cwd=work, text=True).strip()
            if sha != COMMIT:
                raise SystemExit('Upstream tag no longer points to expected commit: '+sha)
        run('npm','ci',cwd=work)
        run('npm','run','build',cwd=work)
        # Compile only the supplied theme, not the upstream demo designs.
        copytree_replace(ROOT/'themes', work/'themes')
        app = work/'apps'/APP_ID
        for f in app.glob('theme_*.js'):
            f.unlink()
        for f in app.glob('*.wad'):
            f.unlink()
        for f in app.glob('font_*.js'):
            f.unlink()
        run('npx','--no-install','tsx','tools/build/build-mgu-themes.ts',cwd=work)
        # The upstream compiler regenerated the theme and palette lists.
        spec = read_json(app/'app.json')
        spec.update(title=TITLE, version=VERSION, description=DESCRIPTION)
        for screen in spec['screens']:
            if screen.get('title') == 'idv7lol':
                screen['title'] = TITLE
        theme_setting = next(s for s in spec['settings'] if s['key']=='clusterTheme')
        if theme_setting['options'] != [['m-performance-diesel','M Performance Diesel']]:
            raise SystemExit('Unexpected compiled themes: '+repr(theme_setting['options']))
        theme_setting['default']='m-performance-diesel'
        # Factory display is the safe initial state.
        next(s for s in spec['settings'] if s['key']=='show')['default']='off'
        write_json(app/'app.json',spec)
        pkg = read_json(app/'package.json')
        pkg['version']=VERSION
        write_json(app/'package.json',pkg)
        page = app/'page.js'
        page_text = page.read_text(encoding='utf-8')
        page_text = page_text.replace("'idv7lol ' + m.version", "'M Performance Diesel ' + m.version")
        page_text = page_text.replace('redline: 7000', 'redline: 4500').replace('(m.redline || 7000)', '(m.redline || 4500)')
        page.write_text(page_text, encoding='utf-8')
        main = app/'main.js'
        main_text = main.read_text(encoding='utf-8')
        main_text = main_text.replace("'idv7lol ' + version + ' starting; themes: '", "'M Performance Diesel ' + version + ' starting; themes: '")
        main_text = main_text.replace('startVehicle(ctx, { redline: 7000 })', 'startVehicle(ctx, { redline: 4500 })')
        main.write_text(main_text, encoding='utf-8')
        with (app/'NOTICE').open('a', encoding='utf-8') as f:
            f.write('\nModified for Rbt1411/id7: M Performance Diesel theme, app name and version changed.\nUpstream commit: '+COMMIT+'\n')
        # Keep the original internal ID, signal interfaces, renderer client and kit.
        manifest = read_json(work/'mgu-repo.json')
        component = manifest['components'][0]
        if component['id'] != APP_ID or component['path'] != 'apps/'+APP_ID:
            raise SystemExit('Unexpected upstream manifest')
        component.update(title=TITLE, description=DESCRIPTION)
        manifest['components']=[component]
        write_json(work/'mgu-repo.json',manifest)
        # Structural and JavaScript checks. The BMW SDK is obtained by the MGU Store
        # from the vehicle, so we do not bundle or redistribute a proprietary SDK.
        for f in sorted(app.glob('*.js')):
            run('node','--check',f,cwd=work)
        run('node','-e',"const i=require('./apps/idv7lol/themes_index.js'); if(i.themes.length!==1||i.themes[0].id!=='nlci-kombi')process.exit(1); require('./apps/idv7lol/'+i.themes[0].module+'.js'); console.log(i.themes)",cwd=work)
        run('python3' if os.name!='nt' else 'python','kit/tools/build.py',APP_ID,'--preview-only',cwd=work)
        # Copy generated output only after all of the above succeeded.
        (ROOT/'apps').mkdir(exist_ok=True)
        copytree_replace(app, ROOT/'apps'/APP_ID)
        copytree_replace(work/'kit', ROOT/'kit')
        shutil.copy2(work/'mgu-repo.json',ROOT/'mgu-repo.json')
        shutil.copy2(work/'LICENSE',ROOT/'LICENSE')
        print('Ready: one compiled theme and MGU Store source at',ROOT)
        print('The preview is not a vehicle test. Do not install other cluster apps concurrently.')

if __name__=='__main__':
    main()
