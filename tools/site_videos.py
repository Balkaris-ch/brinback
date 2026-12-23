"""Records the website's tour videos from the demo UI - made-up windows only, never a real desk.

    python tools/site_videos.py            all clips      python tools/site_videos.py map search   some

Needs Python Playwright and Microsoft Edge; ffmpeg turns each clip into docs/media/<name>.mp4 and a
poster <name>.jpg. Each clip starts its own tools/demo_server.py (the --apps scene for the clips that
show everyday programs), so what one clip saves or opens does not leak into the next."""
import sys, os, time, shutil, subprocess, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright

OUT = tempfile.mkdtemp(prefix="brinback-videos-"); ONLY = sys.argv[1:]; MEDIA = os.path.join(REPO, "docs", "media")
CLAUDE, APPS = "http://127.0.0.1:47399/", "http://127.0.0.1:47401/"
VW, VH = 1440, 900
CURSOR = """
addEventListener('DOMContentLoaded', () => {
  const c = document.createElement('div');
  c.style.cssText = 'position:fixed;left:0;top:0;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:rgba(244,243,240,.9);border:2px solid #0a0a0a;box-shadow:0 0 0 2px rgba(37,247,22,.0),0 4px 14px rgba(0,0,0,.5);z-index:2147483647;pointer-events:none;transition:transform .12s, box-shadow .2s;transform:translate(-100px,-100px)';
  document.body.appendChild(c); let x=-100,y=-100;
  addEventListener('mousemove', e => { x=e.clientX; y=e.clientY; c.style.transform='translate('+x+'px,'+y+'px)'; }, true);
  addEventListener('mousedown', () => { c.style.transform='translate('+x+'px,'+y+'px) scale(.7)'; c.style.boxShadow='0 0 0 8px rgba(37,247,22,.45),0 4px 14px rgba(0,0,0,.5)'; }, true);
  addEventListener('mouseup', () => { c.style.transform='translate('+x+'px,'+y+'px)'; setTimeout(()=>c.style.boxShadow='0 0 0 2px rgba(37,247,22,0),0 4px 14px rgba(0,0,0,.5)', 250); }, true);
});
"""

class Clip:
    def __init__(s, pg): s.pg = pg; s.x = VW / 2; s.y = VH / 2
    def move(s, x, y, ms=700):
        n = max(8, int(ms / 16)); x0, y0 = s.x, s.y
        for k in range(1, n + 1):
            t = k / n; e = t * t * (3 - 2 * t)
            s.pg.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e); s.pg.wait_for_timeout(16)
        s.x, s.y = x, y
    def to(s, loc, ms=700, dx=0.5, dy=0.5):
        b = loc.bounding_box(); s.move(b["x"] + b["width"] * dx, b["y"] + b["height"] * dy, ms)
    def click(s, loc, ms=700, wait=900, **k):
        s.to(loc, ms, **k); s.pg.mouse.down(); s.pg.wait_for_timeout(90); s.pg.mouse.up(); s.pg.wait_for_timeout(wait)
    def type(s, text, delay=55): s.pg.keyboard.type(text, delay=delay)
    def wait(s, ms): s.pg.wait_for_timeout(ms)
    def t(s, text, exact=True): return s.pg.get_by_text(text, exact=exact).first

def apps_scope(c):
    c.pg.get_by_role("button", name="All apps").click(); c.wait(300)

def clip_map(c):
    apps_scope(c); c.move(900, 420, 400); c.wait(600)
    c.to(c.t("shop-frontend - Visual Studio Code", False), 900); c.wait(700)
    c.click(c.pg.locator("#groups").get_by_text("Frontend", exact=True), 900, 1600)
    c.to(c.t("Checkout flow - Figma", False), 800); c.wait(900)
    c.click(c.pg.get_by_role("button", name="All screens", exact=False), 800, 1400)
    c.click(c.pg.locator("#groups").get_by_text("Trading", exact=True), 900, 1600)
    c.click(c.pg.locator("#groups").get_by_text("AI desk", exact=True), 900, 1800)

def wheel(c, dy, steps=12):
    for k in range(steps): c.pg.mouse.wheel(0, dy / steps); c.wait(30)

def clip_pick(c):
    apps_scope(c); c.wait(400)
    c.move(806, 176, 900); c.pg.mouse.down(); c.wait(150)
    c.move(1064, 332, 1200); c.pg.mouse.up(); c.wait(1300)
    c.move(900, 780, 700); wheel(c, 250); c.wait(700)
    c.to(c.t("Three columns"), 700); c.wait(500)
    c.click(c.t("Half and two stacked"), 600, 1800)
    wheel(c, -250); c.wait(600)
    c.click(c.pg.locator("#newName"), 800, 300); c.type("Meetings", 90); c.wait(400)
    c.click(c.pg.locator("#savePicked"), 700, 2200)

def clip_missing(c):
    apps_scope(c)
    c.click(c.pg.locator("#groups").get_by_text("AI desk", exact=True), 900, 1400)
    c.click(c.pg.locator("[data-miss]").first, 900, 1500)
    c.click(c.pg.get_by_role("button", name="Start Postman"), 700, 2200)
    c.move(1100, 80, 700)
    c.click(c.pg.locator("#groups").get_by_text("Browsing", exact=True), 900, 1500)
    c.click(c.pg.locator("[data-miss]").filter(has_text="Pricing research").first, 900, 1500)
    c.click(c.pg.get_by_role("button", name="tabs", exact=False).first, 700, 2800)

def clip_search(c):
    c.click(c.pg.locator("#search"), 900, 300); c.type("pitch", 120); c.wait(1800)
    c.to(c.pg.locator("#sres").get_by_text("Pitch outline", exact=False).first, 800); c.wait(800)
    g = c.pg.locator("[data-sgrp]")
    if g.count(): c.to(g.first, 700); c.wait(900)
    c.move(c.x, c.y + 200, 900); c.wait(800)
    c.click(c.pg.locator("#search"), 700, 200); c.pg.keyboard.press("Control+Enter"); c.wait(2600)

def clip_tell(c):
    c.click(c.pg.locator("#cmdIn"), 900, 300); c.type("put the website sessions side by side on Main", 50); c.wait(500)
    c.pg.keyboard.press("Enter"); c.wait(3600)

def clip_organize(c):
    c.click(c.pg.locator("#organize"), 1000, 1500)
    c.click(c.pg.locator("#orgSay"), 800, 300)
    c.type("client work on the two left screens, the pitch on Main, the rest on Top right", 40); c.wait(400)
    c.click(c.pg.locator('[data-a="ask"]'), 700, 2400)
    c.move(720, 620, 600); wheel(c, 320); c.wait(2000)

def clip_history(c):
    c.click(c.pg.locator("#histBtn"), 1000, 1500)
    c.to(c.pg.get_by_text("Side by side: the website").first, 800); c.wait(1000)
    c.to(c.pg.get_by_text("Normal day").first, 800); c.wait(1500)

def clip_working(c):
    c.click(c.pg.locator('[data-f="working"]'), 1000, 2600)
    c.move(900, 400, 900); c.wait(1200)

def run(name, url, fn, secs_hint=0):
    srv = subprocess.Popen([sys.executable, REPO + "/tools/demo_server.py"] + (["--apps"] if url == APPS else []), cwd=REPO); time.sleep(0.8)
    try: _run(name, url, fn)
    finally: srv.kill(); srv.wait()

def _run(name, url, fn):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        ctx = b.new_context(viewport=dict(width=VW, height=VH), record_video_dir=OUT + "/raw_" + name, record_video_size=dict(width=VW, height=VH))
        ctx.add_init_script(CURSOR)
        pg = ctx.new_page(); t0 = time.time()
        pg.goto(url); pg.wait_for_timeout(1200)
        c = Clip(pg); lead = time.time() - t0
        try: fn(c)
        except Exception as e: print(name, "FAILED", repr(e)[:300]); pg.screenshot(path=OUT + "/fail_" + name + ".png")
        c.wait(500); v = pg.video; ctx.close(); b.close()
        src = v.path(); dst = OUT + "/" + name + ".webm"; shutil.move(src, dst); shutil.rmtree(OUT + "/raw_" + name, ignore_errors=True)
        open(OUT + "/" + name + ".lead", "w").write("%.2f" % lead)
        os.makedirs(MEDIA, exist_ok=True); mp4 = os.path.join(MEDIA, name + ".mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "%.2f" % lead, "-i", dst, "-an", "-vf", "scale=1280:800:flags=lanczos,fps=30", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-tune", "stillimage", mp4], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "%.2f" % (dur * .7), "-i", mp4, "-frames:v", "1", "-q:v", "4", mp4[:-4] + ".jpg"], check=True)
        print(name, "ok", mp4, "%.1fs" % dur)

CLIPS = dict(map=(APPS, clip_map), pick=(APPS, clip_pick), missing=(APPS, clip_missing), search=(CLAUDE, clip_search), tell=(CLAUDE, clip_tell),
             organize=(CLAUDE, clip_organize), history=(CLAUDE, clip_history), working=(CLAUDE, clip_working))
for n, (u, f) in CLIPS.items():
    if not ONLY or n in ONLY: run(n, u, f)
