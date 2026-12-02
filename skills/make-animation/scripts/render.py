#!/usr/bin/env python3
"""Run the same runner as the website (runner.js) in a headless browser to check shot visuals.

Input input.json:
{
  "config":   {"width": 1280, "height": 720, "language": "en"},         // from get_project
  "script":   {"shots": [...]},                                          // the script
  "durations": {"l1": 3.42},                                            // optional; estimated line lengths are used otherwise
  "modules":  [{"id": "mod_x", "name": "base", "code": "..."}],         // in load order, code from get_module
  "shots":    [{"id": "intro", "code": "...", "options": {...}}],       // options as in save_shot (lineMinSeconds, pauseAfter, label…)
  "resources": {"land": "path/to/land-50m.json"}                        // data files that shots read with data('land')
}

For each shot: sweep the whole shot in 0.1 s steps, report runtime errors and timeouts (likely infinite loops), and write a
contact sheet (one frame in the middle and one at the end of each line, labeled with line ID and time). Exit code is 1 if there are errors.

Usage: python render.py input.json --out out/ [--shots intro,map] [--chrome /path/to/chrome]

Zoom (for places that are unclear or suspicious in the contact sheet):
  --zoom shotID:lineID-or-seconds:x,y,w,h[:output-width]
  x,y,w,h are fractions of the full frame (0..1); e.g. map:l3:0.5,0.5,0.3,0.3 zooms into the lower right in the middle of line l3.
  The drawing is vector based, so zooming redraws the region at a higher resolution instead of stretching a bitmap. May be repeated;
  images are saved as zoom_*.png and the sweep is skipped.
"""
import argparse
import asyncio
import json
import os
import sys
import base64
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWEEP_STEP = 0.1
SHOT_TIMEOUT = int(os.environ.get("RENDER_SHOT_TIMEOUT", "90"))          # overall timeout per shot (seconds)
SLOW_FRAME_MS = 1500       # a frame slower than this is reported as slow

PAGE_JS = r"""
async ([input, shotId, sweepStep, sheetW]) => {
  const stub = 'return function () {};';
  const shots = input.shots.map((s) => ({ id: s.id, code: s.id === shotId ? s.code : stub, options: s.options || {} }));
  const optMap = Object.fromEntries(input.shots.map((s) => [s.id, s.options || {}]));
  const timeline = AnimRunner.computeTimeline(input.script, input.durations || null, optMap, (input.config && input.config.language) || 'zh-CN');
  const W = input.config.width, H = input.config.height;
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  canvas.getContext('2d', { willReadFrequently: true });
  const rt = AnimRunner.createRuntime(canvas);
  const result = { errors: [], slow: [], frames: 0, ms: 0, sheet: null };
  const note = (e, t) => {
    const i = (e && e.info) || { kind: 'runtime', id: shotId, message: String(e && e.message || e) };
    const key = [i.kind, i.id, i.line, i.message].join('|');
    if (!result.errors.some((x) => x.key === key)) result.errors.push({ key, kind: i.kind, id: i.id, line: i.line || null, message: i.message, t });
  };
  try { rt.load({ config: input.config, modules: input.modules, shots, timeline, resources: input.resources || {} }); }
  catch (e) { note(e, 0); return result; }
  const sc = timeline.scenes.find((s) => s.id === shotId);
  const t0 = performance.now();
  for (let t = sc.s; t < sc.e - 1e-6; t += sweepStep) {
    const a = performance.now();
    try { rt.render(Math.min(t, sc.e - 0.001), { width: 480, mouth: {} }); } catch (e) { note(e, t); if (result.errors.length >= 5) break; }
    const d = performance.now() - a; if (d > %SLOW%) result.slow.push({ t: +t.toFixed(2), ms: Math.round(d) });
    result.frames++;
  }
  result.ms = Math.round(performance.now() - t0);
  if (result.errors.length) return result;
  // contact sheet: one frame in the middle and one at the end of each line
  const picks = [];
  sc.lines.forEach((l) => { picks.push([l.id + ' mid', l.s + (l.e - l.s) / 2]); picks.push([l.id + ' end', l.e - 0.05]); });
  if (!picks.length) picks.push(['shot mid', (sc.s + sc.e) / 2]);
  const tw = sheetW, th = Math.round(sheetW * H / W), cols = 2, rows = Math.ceil(picks.length / cols), lab = 26;
  const sheet = document.createElement('canvas'); sheet.width = cols * tw; sheet.height = rows * (th + lab);
  const sx = sheet.getContext('2d'); sx.fillStyle = '#111'; sx.fillRect(0, 0, sheet.width, sheet.height);
  picks.forEach(([label, t], n) => {
    const x = (n % cols) * tw, y = Math.floor(n / cols) * (th + lab);
    try { rt.render(t, { width: tw, mouth: {} }); sx.drawImage(canvas, x, y + lab, tw, th); } catch (e) { note(e, t); }
    sx.fillStyle = '#ffd166'; sx.font = '700 16px sans-serif'; sx.textBaseline = 'middle'; sx.fillText(label + '  t=' + t.toFixed(1) + 's', x + 8, y + lab / 2);
  });
  result.sheet = sheet.toDataURL('image/png');
  return result;
}
""".replace("%SLOW%", str(SLOW_FRAME_MS))

ZOOM_JS = r"""
async ([input, shotId, when, rect, outW]) => {
  const stub = 'return function () {};';
  const shots = input.shots.map((s) => ({ id: s.id, code: s.id === shotId ? s.code : stub, options: s.options || {} }));
  const optMap = Object.fromEntries(input.shots.map((s) => [s.id, s.options || {}]));
  const timeline = AnimRunner.computeTimeline(input.script, input.durations || null, optMap, (input.config && input.config.language) || 'zh-CN');
  const sc = timeline.scenes.find((s) => s.id === shotId);
  if (!sc) return { error: 'No such shot: ' + shotId };
  let t;
  if (/^[0-9.]+$/.test(when)) t = sc.s + parseFloat(when);
  else { const l = sc.lines.find((x) => x.id === when); if (!l) return { error: 'No such line in the shot: ' + when }; t = l.s + (l.e - l.s) / 2; }
  t = Math.min(Math.max(t, sc.s), sc.e - 0.001);
  const W = input.config.width, H = input.config.height;
  const [rx, ry, rw, rh] = rect;
  const full = Math.min(2560, Math.max(W, Math.round(outW / rw)));   // render the full frame at this width, then crop the region
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const rt = AnimRunner.createRuntime(canvas);
  try { rt.load({ config: input.config, modules: input.modules, shots, timeline, resources: input.resources || {} }); rt.render(t, { width: full, mouth: {}, subtitles: false }); }
  catch (e) { const i = (e && e.info) || {}; return { error: (i.message || String(e && e.message || e)) + (i.line ? ' (line ' + i.line + ')' : '') }; }
  const fh = Math.round(full * H / W);
  const sx = Math.round(rx * full), sy = Math.round(ry * fh), sw = Math.max(1, Math.round(rw * full)), sh = Math.max(1, Math.round(rh * fh));
  const out = document.createElement('canvas'); out.width = sw; out.height = sh;
  out.getContext('2d').drawImage(canvas, sx, sy, sw, sh, 0, 0, sw, sh);
  return { png: out.toDataURL('image/png'), t: +t.toFixed(2), w: sw, h: sh };
}
"""


async def launch(pw, chrome):
    kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    exe = chrome or os.environ.get("CHROME_PATH")
    if exe:
        kwargs["executable_path"] = exe
    return await pw.chromium.launch(**kwargs)


async def new_page(browser):
    page = await browser.new_page(viewport={"width": 1000, "height": 700})
    await page.goto("about:blank")
    await page.add_script_tag(path=str(HERE / "runner.js"))
    return page


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--out", default="render_out")
    ap.add_argument("--shots", default="", help="only check these shot IDs, comma separated")
    ap.add_argument("--chrome", default=None, help="browser executable (default: Playwright's Chromium, or the CHROME_PATH environment variable)")
    ap.add_argument("--sheet-width", type=int, default=480)
    ap.add_argument("--zoom", action="append", default=[], help="zoom: shotID:lineID-or-seconds:x,y,w,h[:output-width]; repeatable")
    a = ap.parse_args()

    from playwright.async_api import async_playwright

    inp = json.loads(Path(a.input).read_text(encoding="utf-8"))
    base = Path(a.input).resolve().parent
    res = {}
    for rid, p in (inp.get("resources") or {}).items():
        res[rid] = json.loads((base / p).read_text(encoding="utf-8")) if isinstance(p, str) else p
    inp["resources"] = res
    want = [s for s in a.shots.split(",") if s] or [s["id"] for s in inp["shots"]]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)


    if a.zoom:
        bad = 0
        async with async_playwright() as pw:
            browser = await launch(pw, a.chrome)
            page = await new_page(browser)
            for n, z in enumerate(a.zoom):
                parts = z.split(":")
                if len(parts) < 3:
                    print(f"✗ Bad --zoom format: {z}"); bad += 1; continue
                sid, when, box = parts[0], parts[1], parts[2]
                out_w = int(parts[3]) if len(parts) > 3 else 800
                try:
                    rect = [float(v) for v in box.split(",")]
                    assert len(rect) == 4 and rect[2] > 0 and rect[3] > 0
                except Exception:
                    print(f"✗ --zoom region must be x,y,w,h (fractions): {z}"); bad += 1; continue
                try:
                    r = await asyncio.wait_for(page.evaluate(ZOOM_JS, [inp, sid, when, rect, out_w]), SHOT_TIMEOUT)
                except Exception as e:
                    r = {"error": str(e)[:300]}
                if r.get("error"):
                    print(f"✗ zoom {z}: {r['error']}"); bad += 1; continue
                name = out / f"zoom_{n + 1}_{sid}.png"
                name.write_bytes(base64.b64decode(r["png"].split(",", 1)[1]))
                print(f"[zoom] {sid} t={r['t']}s region {box} → {name} ({r['w']}×{r['h']})")
            await browser.close()
        return 1 if bad else 0

    report, bad = {}, 0
    async with async_playwright() as pw:
        browser = await launch(pw, a.chrome)
        page = await new_page(browser)
        for sid in want:
            t0 = time.time()
            try:
                r = await asyncio.wait_for(page.evaluate(PAGE_JS, [inp, sid, SWEEP_STEP, a.sheet_width]), SHOT_TIMEOUT)
            except asyncio.TimeoutError:
                r = {"errors": [{"kind": "shot", "id": sid, "line": None, "message": f"No response for over {SHOT_TIMEOUT} s (likely an infinite loop)", "t": None}], "slow": [], "frames": 0, "ms": 0, "sheet": None}
                try:  # the page may be frozen: restart the whole browser
                    await asyncio.wait_for(browser.close(), 10)
                except Exception:
                    pass
                browser = await launch(pw, a.chrome); page = await new_page(browser)
            except Exception as e:  # page crash etc.
                r = {"errors": [{"kind": "runtime", "id": sid, "line": None, "message": str(e)[:300], "t": None}], "slow": [], "frames": 0, "ms": 0, "sheet": None}
            sheet = r.pop("sheet", None)
            if sheet:
                (out / f"{sid}.png").write_bytes(base64.b64decode(sheet.split(",", 1)[1]))
            for e in r["errors"]:
                e.pop("key", None)
            report[sid] = {**r, "sheet": f"{sid}.png" if sheet else None}
            status = "FAIL" if r["errors"] else "OK"
            print(f"[{status}] {sid}: {r['frames']} frames {r['ms']} ms" + (f", sheet {out / (sid + '.png')}" if sheet else ""))
            for e in r["errors"]:
                bad += 1
                where = f"{e['id']}" + (f" line {e['line']}" if e.get("line") else "")
                print(f"    ✗ {e['kind']} {where}: {e['message']}" + (f" (t={e['t']:.1f}s)" if e.get("t") is not None else ""))
            if r["slow"]:
                print(f"    ⚠ {len(r['slow'])} frames over {SLOW_FRAME_MS} ms, e.g. t={r['slow'][0]['t']}s took {r['slow'][0]['ms']} ms: playback may stutter")
            _ = t0
        await browser.close()
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Report: {out / 'report.json'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
