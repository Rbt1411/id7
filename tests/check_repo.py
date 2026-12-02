#!/usr/bin/env python3
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
a = json.loads((ROOT/'apps/custom_cluster/app.json').read_text())
m = json.loads((ROOT/'mgu-repo.json').read_text())
assert a['id']=='custom_cluster' and a['version']=='1.0.5' and a['autostart'] is False
assert {p.name for p in (ROOT/'apps').iterdir() if p.is_dir()} == {'custom_cluster'}
assert m['apps']['build']['args']==['{id}']
for p in m['apps']['build']['shared']: assert (ROOT/p).is_dir()
for p in a['shared']: assert (ROOT/'shared'/p).is_file(),p
assert (ROOT/'Classic_M_Studio.html').is_file()
print('Repository structure OK')
