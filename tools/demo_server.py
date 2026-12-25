"""Serves the real UI against made-up windows, for README screenshots - so no screenshot of the
project ever shows anyone's actual window titles.  python tools/demo_server.py  -> :47399

Six screens like a real desk: two on top, three across, a tall portrait one on the right. The
Left screen holds two layouts at once - a 2x2 group with a 3-column group stacked in front of it -
because that is the case the map has to make readable."""
import http.server, json, pathlib, sys, time

UI_FILE = pathlib.Path(__file__).resolve().parent.parent / "src" / "ui" / "index.html"

M = [dict(i=0, name="Left", x=-2560, y=0, w=2560, h=1440, primary=False),
     dict(i=1, name="Top left", x=-1374, y=-1446, w=2560, h=1440, primary=False),
     dict(i=2, name="Main", x=0, y=0, w=2560, h=1440, primary=True),
     dict(i=3, name="Top right", x=1186, y=-1440, w=2560, h=1440, primary=False),
     dict(i=4, name="Right", x=2560, y=0, w=2560, h=1440, primary=False),
     dict(i=5, name="Far right", x=5120, y=-1245, w=1100, h=3840, primary=False)]
MON = {m["i"]: m for m in M}

# --apps: the same desk filled with everyday programs instead of Claude sessions - for the website's
# videos of Brinback with any app. Each made-up session title maps to a program window.
APPS = "--apps" in sys.argv
APP = {"Website redesign": ("shop-frontend - Visual Studio Code", "Code"), "Design system": ("localhost:3000 - Google Chrome", "chrome"),
       "Copy review": ("npm run dev - Windows Terminal", "WindowsTerminal"), "Analytics": ("Checkout flow - Figma", "Figma"),
       "Market research": ("Market report 2026 - Google Chrome", "chrome"), "Interview notes": ("Interview notes - Notion", "Notion"),
       "Competitor map": ("Competitor map.xlsx - Excel", "EXCEL"), "API refactor": ("API refactor - Claude", "claude"),
       "Release notes": ("ChatGPT", "ChatGPT"), "Data pipeline": ("pipeline.py - PyCharm", "pycharm64"),
       "Mobile app": ("#launch - Slack", "slack"), "Store listing": ("Inbox - Outlook", "olk"),
       "Onboarding docs": ("Weekly sync - Zoom", "Zoom"), "Pitch outline": ("Pitch deck.pptx - PowerPoint", "POWERPNT"),
       "Support inbox": ("BTCUSD - TradingView", "TradingView"), "Billing": ("Portfolio.xlsx - Excel", "EXCEL"),
       "Daily log": ("Discover Weekly - Spotify", "Spotify"), "Scratchpad": ("todo.txt - Notepad", "Notepad")}
GROUP_NAMES = {"Website": "Frontend", "Research": "Research", "Platform": "AI desk", "Operations": "Trading", "Browsing": "Browsing"}

W = []
def win(title, mon, fx, fy, fw, fh, z, snapped=True, process="claude"):
    """A window by fractions of its screen; x/y/w/h include the invisible 7px border like Windows."""
    if APPS and title in APP: title, process = APP[title]
    m = MON[mon]
    vx, vy, vw, vh = m["x"] + round(fx * m["w"]), m["y"] + round(fy * m["h"]), round(fw * m["w"]), round(fh * m["h"])
    w = dict(h=str(1000 + len(W)), title=title, process=process, claude=process == "claude", x=vx - 7, y=vy, w=vw + 14, h2=vh + 7,
             vx=vx, vy=vy, vw=vw, vh=vh, min=False, max=False, z=z, mon=mon, snapped=snapped)
    W.append(w)
    return w

Q = [(0, 0, .5, .5), (.5, 0, .5, .5), (0, .5, .5, .5), (.5, .5, .5, .5)]
T3 = [(0, 0, 1 / 3, 1), (1 / 3, 0, 1 / 3, 1), (2 / 3, 0, 1 / 3, 1)]
H2 = [(0, 0, .5, 1), (.5, 0, .5, 1)]

# Left: a 2x2 (behind) and three columns (in front)
web = [win(t, 0, *Q[k], z=20 + k) for k, t in enumerate(["Website redesign", "Design system", "Copy review", "Analytics"])]
res = [win(t, 0, *T3[k], z=1 + k) for k, t in enumerate(["Market research", "Interview notes", "Competitor map"])]
# Main: a saved 2x2 with one session not open
core = [win(t, 2, *Q[k], z=4 + k) for k, t in enumerate(["API refactor", "Release notes", "Data pipeline"])]
# Top left: two snapped side by side in Windows, not saved yet
snap = [win(t, 1, *H2[k], z=8 + k) for k, t in enumerate(["Mobile app", "Store listing"])]
# Top right: windows just placed, not grouped
loose = [win("Onboarding docs", 3, .08, .1, .45, .6, 10, snapped=False), win("Pitch outline", 3, .5, .3, .42, .55, 11, snapped=False),
         win("Mail", 3, .3, .55, .3, .35, 12, snapped=False, process="outlook")]
# Right: halves, saved
ops = [win(t, 4, *H2[k], z=14 + k) for k, t in enumerate(["Support inbox", "Billing"])]
# Far right: a tall column of two
tall = [win("Daily log", 5, 0, 0, 1, .5, 16, snapped=False), win("Scratchpad", 5, 0, .5, 1, .5, 17, snapped=False)]

# When each made-up session was last used: a few hours apart, the last ones weeks ago.
for k, w in enumerate(W):
    if w["claude"]: w["active"] = int((time.time() - k * k * 2400) * 1000)
# Claude is in the middle of a turn in these (the Working filter).
for w in W: w["working"] = w["title"] in ("Interview notes", "Billing", "Onboarding docs", "API refactor - Claude")

def slots(ws, missing=(), shape=Q, mon=None, layout=True):
    out = []
    for k, w in enumerate(ws):
        out.append(dict(i=k, title=w["title"], savedTitle=w["title"], sessionId=None, process=w["process"], kind="claude" if w["process"] == "claude" else "app", tabs=0, x=w["x"], y=w["y"], w=w["w"], h2=w["h2"],
                        max=False, z=k, mon=w["mon"], open=True, h=w["h"], layout=layout, zone="layout" if layout else None))
    for t in missing:
        t, proc, tabs = t if isinstance(t, tuple) else (t, "claude", 0)
        kind = "claude" if proc == "claude" else "browser" if proc in ("chrome", "msedge") else "app"
        k = len(out); fx, fy, fw, fh = shape[k]; m = MON[mon]
        out.append(dict(i=k, title=t, savedTitle=t, sessionId=None, process=proc, kind=kind, tabs=tabs, x=m["x"] + round(fx * m["w"]) - 7, y=m["y"] + round(fy * m["h"]),
                        w=round(fw * m["w"]) + 14, h2=round(fh * m["h"]) + 7, max=False, z=k, mon=mon, open=False, h=None, layout=layout, zone="layout" if layout else None))
    return out

G = [dict(id="web", name="Website", auto=True, saved="21 Nov 09:20", snap=False, slots=slots(web)),
     dict(id="res", name="Research", auto=True, saved="21 Nov 10:05", snap=False, slots=slots(res)),
     dict(id="core", name="Platform", auto=True, saved="20 Nov 18:02", snap=False, slots=slots(core, missing=("Load testing",), mon=2)),
     dict(id="ops", name="Operations", auto=False, saved="19 Nov 16:40", snap=False, slots=slots(ops)),
     # Not open at all: a Chrome window with its tabs, and the ChatGPT app.
     dict(id="web2", name="Browsing", auto=True, saved="18 Nov 11:12", snap=False,
          slots=slots([], missing=(("Pricing research - Google Chrome", "chrome", 7), ("ChatGPT", "ChatGPT", 0)), shape=H2, mon=3, layout=False))]
for g in G:
    g["open"] = sum(s["open"] for s in g["slots"])
    if APPS: g["name"] = GROUP_NAMES.get(g["name"], g["name"])
if APPS:   # the AI desk's missing window is a program too
    for s in G[2]["slots"]:
        if not s["open"]: s.update(title="Postman", savedTitle="Postman", process="Postman", kind="app")

def det(key, mon, kind, ws, saved=None, hidden=False):
    return dict(key=key, mon=mon, monName=MON[mon]["name"], kind=kind, index=int(key.split("-")[1]), tiled=True, coverage=1, behind=0,
                hidden=hidden, handles=[w["h"] for w in ws], snap=[w["h"] for w in ws] if kind == "snap" else [], savedAs=saved)
D = [det("0-0", 0, "snap", res, "Research"), det("0-1", 0, "snap", web, "Website", hidden=True), det("1-0", 1, "snap", snap),
     det("2-0", 2, "snap", core), det("3-0", 3, "placed", loose[:2]), det("4-0", 4, "snap", ops, "Operations")]
# The layouts Brinback offers for picked windows (Arrange.For in src/Brinback.cs), 2 to 4 windows.
T, TT = 1/3, 2/3
ARRANGE = {
  "2": [dict(id="halves", name="Side by side", boxes=[[0,0,.5,1],[.5,0,.5,1]]), dict(id="wideLeft", name="Wide and narrow", boxes=[[0,0,TT,1],[TT,0,T,1]]),
        dict(id="wideRight", name="Narrow and wide", boxes=[[0,0,T,1],[T,0,TT,1]]), dict(id="stack", name="Top and bottom", boxes=[[0,0,1,.5],[0,.5,1,.5]])],
  "3": [dict(id="thirds", name="Three columns", boxes=[[0,0,T,1],[T,0,T,1],[TT,0,T,1]]), dict(id="halfTwo", name="Half and two stacked", boxes=[[0,0,.5,1],[.5,0,.5,.5],[.5,.5,.5,.5]]),
        dict(id="twoHalf", name="Two stacked and half", boxes=[[0,0,.5,.5],[0,.5,.5,.5],[.5,0,.5,1]]), dict(id="wideMiddle", name="Wide middle", boxes=[[0,0,.25,1],[.25,0,.5,1],[.75,0,.25,1]])],
  "4": [dict(id="grid", name="Grid 2 x 2", boxes=[[0,0,.5,.5],[.5,0,.5,.5],[0,.5,.5,.5],[.5,.5,.5,.5]]), dict(id="columns", name="Four columns", boxes=[[0,0,.25,1],[.25,0,.25,1],[.5,0,.25,1],[.75,0,.25,1]]),
        dict(id="halfThree", name="Half and three stacked", boxes=[[0,0,.5,1],[.5,0,.5,T],[.5,T,.5,T],[.5,TT,.5,T]])],
}
STATE = dict(monitors=M, arrange=ARRANGE, windows=W, groups=G, detected=D, detectedAll=D, claudeFound=True, ask=True, undo="Organize sessions", version="1.9.7", platform="windows",
             update=dict(version="1.7.3", working=False, error=None) if "--update" in sys.argv else None,   # shows the Update button
            
             settings=dict(autoRestore=True, startWithWindows=True, keepSnaps=False, hotkey="Ctrl+Alt+Shift+C", hotkeyProblem=None))

RULES = {}   # Organize sessions: the areas set in the window, kept while the demo runs

class H(http.server.BaseHTTPRequestHandler):
    def send(self, code, body, ct):
        b = body.encode(); self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/api/state"): return self.send(200, json.dumps(STATE), "application/json")
        # read on every request, so UI edits show on reload
        return self.send(200, UI_FILE.read_text(encoding="utf-8").replace("__TOKEN__", "demo"), "text/html; charset=utf-8")
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        op = body.get("op")
        if op == "history":   # made-up steps and one saved layout
            return self.send(200, json.dumps(dict(undo="Organize sessions", layouts=[dict(id="l1", name="Normal day", saved="05 Dec 09:12", windows=14, claude=9)],
                steps=[dict(id="s3", at="05 Dec 15:45:06", what="Organize sessions", moved=13, groups=True, undone=False, putBack=False),
                       dict(id="s2", at="05 Dec 15:39:53", what="Side by side: the website", moved=4, groups=False, undone=True, putBack=False),
                       dict(id="s1", at="05 Dec 15:30:47", what="Save group Pitch", moved=0, groups=True, undone=False, putBack=False)])), "application/json")
        if op in ("undo", "putBack", "putLayout", "saveLayout", "deleteLayout"):
            return self.send(200, json.dumps(dict(ok=True, message="Demo: nothing moves here.")), "application/json")
        if op == "search":   # what the sessions are about, made up: Brinback reads it from Claude's own files
            q = (body.get("q") or "").lower()
            said = {"Pitch outline": "... the investor pitch deck needs the market slide before Friday ...",
                    "Market research": "... sizing the market for the pitch deck, three sources ...",
                    "Release notes": "... release notes for the API refactor, what changed for users ..."}
            res = [dict(h=w["h"], title=w["title"], hits=s.count(q.split()[0]) if q else 0, exact=q in s, named=False, folder="", snippet=s)
                   for w in W for t, s in said.items() if w["title"] == t and q and len(q) > 1 and all(x in s.lower() for x in q.split())]
            # The line the Claude app keeps on how each session's last turn ended, made up.
            last = {"Pitch outline": ("Market slide drafted, two numbers still to check", "confirm the market size source"),
                    "Market research": ("Three market sources compared in a table", None),
                    "Release notes": ("Release notes written for the API refactor", None),
                    "Website redesign": ("New home page layout ready for review", "pick one of the two hero images"),
                    "Mobile app": ("Login screen fixed, build passes", None),
                    "Onboarding docs": ("First two onboarding pages written", None)}
            about = {w["h"]: dict(status=st, needs=nd, cat="blocked" if nd else "completed", last=None) for w in W for t, (st, nd) in last.items() if w["title"] == t}
            # Sessions that are not open, made up: Brinback finds them in its text index of every conversation.
            old = [("local_demo1", "Pitch deck, first draft", "pitch", 9 * 864e5, False, "... first outline of the pitch deck: problem, market, team, ask ..."),
                   ("local_demo2", "Investor list", "pitch", 31 * 864e5, True, "... the investor list for the pitch, twelve names, warm intros first ..."),
                   ("local_demo3", "Landing page copy", "site", 4 * 864e5, False, "... landing page copy, hero line and the pricing section ..."),
                   ("gpt_00000000-0000-0000-0000-000000000001", "Pitch deck pictures", "", 2 * 864e5, False, "... four pictures for the pitch deck, same style as the cover ...")]
            closed = [dict(key=k, cli=None, app="ChatGPT" if k.startswith("gpt_") else None, title=t, folder=f, active=int(time.time() * 1000 - age), archived=arc, hits=s.lower().count(q.split()[0]), exact=q in s.lower(), named=False, snippet=s, why=None)
                      for k, t, f, age, arc, s in old if q and len(q) > 2 and all(x in s.lower() for x in q.split())]
            return self.send(200, json.dumps(dict(results=res, about=about, reading=False, read=12, total=12, closed=closed, closedReading=False, closedRead=40, closedTotal=40)), "application/json")
        if op == "command":   # what Claude would make of a sentence in the box at the top, made up
            time.sleep(1.4)
            say = (body.get("say") or "").lower()
            if "close" in say:
                return self.send(200, json.dumps(dict(confirm="demo", closing=["Copy review", "Analytics"], done="Nothing else to do.")), "application/json")
            said = (["Side by side on Main: Website redesign, Design system, Copy review", "Saved as group Website on Main"] if "website" in say else
                    ["Minimized 3 windows about invoices: Billing, Support inbox, Daily log"] if "minim" in say else
                    ["Moved group Research to Right", "Renamed Research to Pitch"] if "pitch" in say or "move" in say else
                    ["Brought 4 windows to the front"])
            return self.send(200, json.dumps(dict(said=said, done="Done - one step in History.", undo=True)), "application/json")
        if op == "arrange":   # the picked windows go into the layout's places on that screen, as Brinback does
            boxes = next((a["boxes"] for k in ARRANGE.values() for a in k if a["id"] == body.get("layout")), None)
            m = MON.get(body.get("mon"), MON[2]); ws = [w for h in body.get("handles") or [] for w in W if w["h"] == h]
            for z, (w, (fx, fy, fw, fh)) in enumerate(zip(ws, boxes or [])):
                vx, vy, vw, vh = m["x"] + round(fx * m["w"]), m["y"] + round(fy * m["h"]), round(fw * m["w"]), round(fh * m["h"])
                w.update(vx=vx, vy=vy, vw=vw, vh=vh, x=vx - 7, y=vy, w=vw + 14, h2=vh + 7, mon=m["i"], snapped=True, z=40 + z)
            return self.send(200, json.dumps(dict(ok=True, message="Arranged %d windows on %s - a Windows snap group." % (len(ws), m["name"]))), "application/json")
        if op == "save":   # a new group of the picked windows
            ws = [w for h in body.get("handles") or [] for w in W if w["h"] == h]
            g = dict(id="new%d" % len(G), name=body.get("name") or "Group", auto=True, saved="just now", snap=False, slots=slots(ws))
            g["open"] = len(ws); G.insert(0, g)
            return self.send(200, json.dumps(dict(ok=True, id=g["id"], message="Saved " + g["name"] + " - " + str(len(ws)) + " windows.")), "application/json")
        if op == "openSlot":   # the window opens and goes into its place, as Brinback does
            g = next((g for g in G if g["id"] == body.get("id")), None)
            sl = g["slots"][body.get("index", 0)] if g else None
            if not sl or sl["open"]: return self.send(200, json.dumps(dict(ok=True, message="It is open already.")), "application/json")
            what = ("Opening the Chrome window with its %d tabs." % sl["tabs"]) if sl["kind"] == "browser" else ("Opened in its own window." if sl["kind"] == "claude" else "Starting " + sl["title"] + ".")
            w = dict(h=str(1000 + len(W)), title=sl["title"], process=sl["process"], claude=sl["process"] == "claude", x=sl["x"], y=sl["y"], w=sl["w"], h2=sl["h2"],
                     vx=sl["x"] + 7, vy=sl["y"], vw=sl["w"] - 14, vh=sl["h2"] - 7, min=False, max=False, z=60, mon=sl["mon"], snapped=True, working=False)
            W.append(w); sl.update(open=True, h=w["h"]); g["open"] += 1
            return self.send(200, json.dumps(dict(ok=True, message=what + " It goes into its place in " + g["name"] + ".")), "application/json")
        if op == "openSession":
            return self.send(200, json.dumps(dict(ok=True, message="Demo: this would open the session in its own window.")), "application/json")
        if op == "setRules":
            RULES.clear(); RULES.update(body.get("rules") or {})
            return self.send(200, json.dumps(dict(ok=True)), "application/json")
        if op == "findAsk" or (op == "organizeAsk" and (body.get("say") or "").lower().startswith("show")):
            # Claude's pick of the sessions about a subject, made up
            picks = [("Pitch outline", "the deck itself, market slide"), ("Market research", "market sizing for the pitch"), ("Interview notes", "customer quotes for the deck")]
            res = [dict(h=w["h"], title=w["title"], why=why) for t, why in picks for w in W if w["title"] == t]
            out = dict(about="the investor pitch", results=res, note="",
                       closed=[dict(key="local_demo1", cli=None, title="Pitch deck, first draft", folder="pitch", active=int(time.time() * 1000 - 9 * 864e5), archived=False, hits=4, exact=True, named=False, snippet=None, why="the first outline of the deck")])
            return self.send(200, json.dumps(out if op == "findAsk" else dict(show=out)), "application/json")
        if op == "organizeAsk":   # what Claude would make of the sentence, made up
            RULES.clear(); RULES.update(dict(said=body.get("say"), keep=True, extras=["Top right"], areas=[
                dict(name="Website", screens=["Left", "Top left"], folders=[], words=["website", "design"], sessions=["Copy review", "Analytics"]),
                dict(name="Pitch", screens=["Main"], folders=[], words=["pitch", "market"], sessions=["Interview notes", "Competitor map"])]))
            return self.send(200, json.dumps(dict(rules=RULES, skip=["Far right"], note="")), "application/json")
        if op == "organizePlan":
            skip = set(body.get("skip") or [])
            use = [m for m in sorted(M, key=lambda m: (not m["primary"], m["x"])) if m["name"] not in skip]
            rules = dict(areas=RULES.get("areas") or [], extras=RULES.get("extras") or [], said=RULES.get("said"), keep=RULES.get("keep", True))
            base = dict(screens=M, rules=rules, ask=True, folders=["website", "research"], kept=0, keptGroups=0)
            if not use: return self.send(200, json.dumps(dict(base, problem="Every screen is left out - tick at least one.")), "application/json")
            if rules["areas"]:   # by areas: a session belongs where it was put, or where a word of the area is in its name
                names = {m["name"]: m for m in use}
                cl = [w for w in W if w["claude"]]
                def fits(w, a): return w["title"] in a["sessions"] or any(x.lower() in w["title"].lower() for x in a["words"] + [a["name"]])
                groups, left, taken = [], list(cl), set()
                shape = {1: "full", 2: "halves", 3: "halfTwo", 4: "grid"}
                def lay(ws, scr, area, tight):
                    n = len(ws)
                    if not n: return
                    g = max(1, (n + 3) // 4 if tight else max((n + 3) // 4, min(len(scr), n // 2)))
                    at = 0
                    for k in range(g):
                        size = n // g + (1 if k < n % g else 0); part = ws[at:at + size]; at += size
                        m = scr[k % len(scr)]
                        groups.append(dict(name=area + ("" if k == 0 else " %d" % (k + 1)), area=area, layout=shape[len(part)], mon=m["i"], monName=m["name"],
                                           handles=[w["h"] for w in part], titles=[w["title"] for w in part]))
                for a in rules["areas"]:
                    mine = [w for w in left if fits(w, a)]; left = [w for w in left if w not in mine]
                    scr = [names[s] for s in a["screens"] if s in names]
                    if not scr: left += mine; continue
                    taken |= {m["i"] for m in scr}; lay(mine, scr, a["name"], False)
                ex = [names[s] for s in rules["extras"] if s in names] or [m for m in use if m["i"] not in taken] or use
                lay(left, ex, "Extras", True)
                return self.send(200, json.dumps(dict(base, groups=groups)), "application/json")
            sets = [(["Website redesign", "Design system", "Copy review", "Analytics"], "Website · Design", "grid"),
                    (["Market research", "Pitch outline", "Interview notes"], "Pitch · Market", "halfTwo"),
                    (["API refactor", "Release notes"], "Release · API", "halves"),
                    (["Mobile app", "Store listing", "Onboarding docs"], "Mobile · Store", "halfTwo")]
            byt = {w["title"]: w for w in W}
            groups = [dict(name=n, layout=l, mon=use[k % len(use)]["i"], monName=use[k % len(use)]["name"],
                           handles=[byt[t]["h"] for t in ts], titles=ts) for k, (ts, n, l) in enumerate(sets)]
            return self.send(200, json.dumps(dict(base, groups=groups)), "application/json")
        return self.send(200, json.dumps(dict(ok=True, message="Demo - nothing moved.")), "application/json")
    def log_message(self, *a): pass

http.server.ThreadingHTTPServer(("127.0.0.1", 47398 if "--update" in sys.argv else 47401 if APPS else 47399), H).serve_forever()
