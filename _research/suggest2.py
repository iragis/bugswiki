import json, urllib.parse, urllib.request, string, time

SEEDS = [
 # mobile cluster
 "t3 code ios","t3 code iphone","t3 code ipad","t3 code android","t3 code mobile",
 "t3 code phone","t3 code app store","t3 code pwa","t3 code tablet",
 # codex problem space
 "codex app-server","codex error","codex not working","codex failed","codex cli error",
 "codex won't start","codex crash","codex vscode","codex desktop","codex windows",
 "codex install","codex login","codex config","codex mcp","codex sandbox",
 "codex rate limit","codex timeout","codex permission","codex wsl","codex docker",
 "codex plugin","codex extension","codex chrome","codex browser","codex agent",
 "how to fix codex","why is codex",
]

def q(term):
    url = "https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q=" + urllib.parse.quote(term)
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8","ignore"))[1]
    except Exception:
        return []

out = set()
terms = list(SEEDS)
for s in ["codex app-server ", "codex error ", "codex not "]:
    for c in string.ascii_lowercase:
        terms.append(s + c)
for t in terms:
    for r in q(t):
        out.add(r.lower())
    time.sleep(0.12)

mob = sorted(x for x in out if any(k in x for k in ["ios","iphone","ipad","android","mobile","phone","tablet","app store","pwa"]))
cdx = sorted(x for x in out if "codex" in x and not any(k in x for k in ["icd","cpt","medical","warhammer","seat","vitamin","cream","laser"]))
print("=== MOBILE (%d) ===" % len(mob))
for x in mob: print(" ", x)
print("=== CODEX (%d) ===" % len(cdx))
for x in cdx: print(" ", x)
