#!/usr/bin/env python3
"""Reproduce Store partial checkout and collision IDs without a BMW SDK."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tarfile, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT/'apps/custom_cluster/app.json').read_text())
config = json.loads((ROOT/'mgu-repo.json').read_text())['apps']['build']
for assigned in ('custom_cluster', 'custom_cluster2'):
    for separate in (True, False):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            checkout = tmp/'checkout'; checkout.mkdir()
            for path in config['shared']:
                shutil.copytree(ROOT/path, checkout/path)
            app = checkout/'apps'/assigned
            shutil.copytree(ROOT/'apps/custom_cluster', app)
            spec = dict(manifest, id=assigned)
            (app/'app.json').write_text(json.dumps(spec), encoding='utf-8')
            # Store creates an empty output directory outside the source tree.
            output = tmp/'output' if separate else checkout/'dist'
            output.mkdir()
            env = dict(os.environ, MGU_OUT=str(output))
            subprocess.run([sys.executable, config['python'], assigned], cwd=checkout, env=env, check=True)
            name = f'{assigned}@{spec["version"]}.tgz'
            expected = checkout/config['output'].format(id=assigned, version=spec['version'])
            assert expected.is_file(), expected
            assert sorted(p.name for p in output.glob('*.tgz')) == [name]
            assert hashlib.sha256(expected.read_bytes()).digest() == hashlib.sha256((output/name).read_bytes()).digest()
            with tarfile.open(expected, 'r:gz') as archive:
                pkg = json.load(archive.extractfile('package/package.json'))
                assert pkg['name']==assigned and pkg['version']==spec['version']
                assert 'package/javascript/app.js' in archive.getnames()
                assert not any('/node_modules/oap-sdk' in n for n in archive.getnames())
                assert assigned in json.load(archive.extractfile('package/config/base.json'))['settings']
            print('PASS:', assigned, 'separate MGU_OUT' if separate else 'MGU_OUT=dist', expected.stat().st_size, 'bytes', flush=True)
