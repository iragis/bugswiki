import json, urllib.parse, urllib.request, time
SEEDS = [
 "codex 429","codex too many requests","codex stream error","codex exceeded retry limit",
 "codex rate limit","codex rate limit reached","codex permission denied","codex sandbox",
 "codex sandbox error","codex couldn't set up","codex non-admin sandbox","CodexSandboxOffline",
 "codex fetch_head permission denied","codex workspace-write","codex exec sandbox",
 "codex landlock","codex approval","codex escalated permissions","codex retry limit",
 "codex 5 hour limit","codex usage limit","codex weekly limit",
]
def q(t):
    try:
        u="https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q="+urllib.parse.quote(t)
        r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(r,timeout=10) as f:
            return json.loads(f.read().decode("utf-8","ignore"))[1]
    except Exception: return []
out={}
for s in SEEDS:
    for x in q(s): out.setdefault(x.lower(),set()).add(s)
    time.sleep(0.12)
for k in sorted(out): print(k)
print("TOTAL", len(out))
