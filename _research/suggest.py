import json, urllib.parse, urllib.request, string, time, sys

SEEDS = ["t3 code","t3code","t3 code docs","t3code docs","t3 code documentation",
         "t3 code install","t3 code setup","t3 code claude","t3 code codex",
         "t3 code remote","t3 code error","t3 code vs","t3 code windows",
         "t3 code mac","t3 code linux","t3 code worktree","t3 code port",
         "npx t3","t3 serve","t3 code github","t3 code theo","t3 code free",
         "t3 code review","t3 code alternative","t3 code tutorial","t3 code guide",
         "t3 code api","t3 code config","t3 code update","t3 code shortcuts"]

def q(term):
    url = "https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q=" + urllib.parse.quote(term)
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8","ignore"))[1]
    except Exception as e:
        return []

out = {}
terms = list(SEEDS)
for s in ["t3 code ", "t3code "]:
    for c in string.ascii_lowercase:
        terms.append(s + c)
for t in terms:
    res = q(t)
    for r in res:
        out.setdefault(r.lower(), set()).add(t)
    time.sleep(0.15)

print(f"TOTAL {len(out)}")
for k in sorted(out):
    print(k)
