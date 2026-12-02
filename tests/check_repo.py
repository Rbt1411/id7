#!/usr/bin/env python3
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
v = ROOT / 'vendors/custom_cluster_core'
app = 'custom_cluster'
m = json.loads((ROOT/'mgu-repo.json').read_text())
assert m['apps']['build']['output'] == 'dist/{id}@{version}.tgz'
assert not m.get('tools')
assert {p.name for p in (ROOT/'apps').iterdir() if p.is_dir()} == {app}
assert {p.name for p in (ROOT/'vendors').iterdir() if p.is_dir()} == {'custom_cluster_core'}
assert {p.name for p in (v/'apps').iterdir() if p.is_dir()} == {app}
for path in m['apps']['build']['shared']:
    assert (ROOT/path).exists(), path
spec = json.loads((ROOT/'apps'/app/'app.json').read_text())
assert spec['id'] == app and spec['version'] == '1.0.4'
for p in (ROOT/'apps'/app).rglob('*'):
    if p.is_file():
        assert p.read_bytes() == (v/'apps'/app/p.relative_to(ROOT/'apps'/app)).read_bytes(), p
assert (ROOT/'apps'/app/'icon.png').is_file()
assert (v/'Classic_M_Studio.html').is_file()
print('APP OK', app, spec['version'])
print('ALL REPO STRUCTURE CHECKS PASSED')
