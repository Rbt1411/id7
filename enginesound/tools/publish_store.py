#!/usr/bin/env python3
"""Expose Engine Sound only after the compatible native payload passed CI. Never touch the cluster app."""
import argparse, json, os, subprocess, tempfile
from pathlib import Path
ES = Path(__file__).resolve().parents[1]
ROOT = ES.parent
TOOL = ES/'tool/lfb-enginesound'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check-only',action='store_true')
args=parser.parse_args()
app=json.loads((ES/'apps/lfb_enginesound/app.json').read_text())
component=json.loads((TOOL/'component.json').read_text())
entries=json.loads((ES/'store-components.json').read_text())
assert app['id']=='lfb_enginesound' and component['id']=='lfb-enginesound'
assert app['version']==component['version']==app['requires'][component['id']]
assert entries[0]['id']==component['id'] and entries[1]['id']==app['id']
assert entries[1]['requires']==app['requires'] and entries[0]['requires']==component['requires']
assert app['mguHmi']==component['mguHmi']==['ID7']
for entry in entries:
    assert (ROOT/entry['path']).is_dir(),entry['path']
for key in ('python',): assert (ROOT/entries[1]['build'][key]).is_file()
for folder in entries[1]['build']['shared']: assert (ROOT/folder).is_dir()
manifest_path=ROOT/'mgu-repo.json'
manifest=json.loads(manifest_path.read_text())
assert manifest['schema']==1
cluster=[x for x in manifest['components'] if x['id']=='idv7lol']
assert len(cluster)==1, 'The existing cluster must be present exactly once'
assert cluster[0]['path']=='apps/idv7lol'
assert len({x['id'] for x in manifest['components']})==len(manifest['components'])
if args.check_only:
    print('Store manifest, app/service version and isolated build paths OK (native files not checked in check-only mode)')
    raise SystemExit(0)
# The app and service will be visible only in the same commit as the verified native files.
for f in component['files']:
    p=TOOL/f['path']; assert p.is_file(),f['path']
    if f.get('mode')=='0755':
        assert p.stat().st_mode & 0o111
        subprocess.run(['python3',str(ES/'tools/check_glibc.py'),str(p)],cwd=ES/'synth/common',check=True)
for unit in component['units']: assert (TOOL/unit['name']).is_file()
new_ids={x['id'] for x in entries}
manifest['components']=[c for c in manifest['components'] if c['id'] not in new_ids]+entries
assert [x for x in manifest['components'] if x['id']=='idv7lol']==cluster
fd,tmp=tempfile.mkstemp(prefix='mgu-repo-',dir=ROOT)
with os.fdopen(fd,'w') as f: json.dump(manifest,f,indent=2,ensure_ascii=False); f.write('\n')
os.chmod(tmp,0o644); os.replace(tmp,manifest_path)
print('Store manifest ready: existing Custom Cluster + Engine Sound app and verified service')
