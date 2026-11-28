# PR World showcase (static, no backend)

The finished 12-PR Nordbank run, as a static site: the built viewer (`world-v5/viewer2/dist`) plus
the run's data (`world-v5/viewer/data`). No server and no Python. When `/api/me` does not answer,
the viewer runs in its built-in **no-server mode** and reads everything from `data/`.

Everything there is to *see* works: the PR list, verdicts, trust, findings, the code map, diffs and
"Play the build". What needs the server does not appear: sign-in, people and access, signing, and
admin.

## Deploy on Vercel

Vercel → **Add New → Project** → import `pr-world` → **Root Directory:** `showcase` → Deploy.
Keep "Include files outside the root directory in the Build Step" switched on: the build copies
from `../world-v5`. No environment variables are needed.

## Try it locally

```bash
cd showcase && sh -c "$(python3 -c "import json;print(json.load(open('vercel.json'))['buildCommand'])")"
cd site && python3 -m http.server 8794      # http://127.0.0.1:8794
```
