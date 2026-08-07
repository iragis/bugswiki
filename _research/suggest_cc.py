import json, urllib.parse, urllib.request, time
SEEDS = [
 "claude code error","claude code not working","claude code failed","claude code crash",
 "claude code permission","claude code install error","claude code mcp error",
 "claude code api error","claude code rate limit","claude code hook error",
 "claude code timeout","claude code windows","claude code wsl","claude code sandbox",
 "claude code login","claude code auth","claude code usage limit","claude code 429",
 "claude code stuck","claude code cannot","claude code unable to","claude code fix",
 "claude code npm","claude code command not found","claude code exit code",
]
def q(t):
    try:
        u="https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q="+urllib.parse.quote(t)
        r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(r,timeout=10) as f:
            return json.loads(f.read().decode("utf-8","ignore"))[1]
    except Exception: return []
out=set()
for s in SEEDS:
    for x in q(s): out.add(x.lower())
    time.sleep(0.12)
for k in sorted(out): print(k)
print("TOTAL", len(out))
