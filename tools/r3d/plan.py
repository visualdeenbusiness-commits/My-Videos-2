import json, sys
# jobs/r3d.json: {"id": "...", "chunk": 900, "windows": ["name", ...]} ; cfgs in tools/r3d/cfg/<id>/<name>.json
r = json.load(open('jobs/r3d.json')); m = [{'w': a, 'f0': b, 'f1': c} for a, b, c in r.get('chunks', [])]
for n in r.get('windows', []):
    c = json.load(open(f"tools/r3d/cfg/{r['id']}/{n}.json")); L = c['lines']; tot = int(round((L[-1][1] + c.get('post', .6)) * 30)) if 'frames' not in c else c['frames']
    k = r.get('chunk', 900)
    for f0 in range(0, tot, k): m.append({'w': n, 'f0': f0, 'f1': min(tot, f0 + k)})
print(json.dumps({'include': m}))
