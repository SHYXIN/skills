#!/usr/bin/env python3
"""Headless-browser (Edge CDP) smoke/interaction test for the built HTML homepages."""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import websocket

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
_CANDIDATES = [
    os.environ.get("LK_BROWSER"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
EDGE = next((p for p in _CANDIDATES if p and Path(p).exists()), None)
if not EDGE:
    raise RuntimeError("No Edge/Chrome found; set LK_BROWSER to the browser executable")
PORT = 9444


class Browser:
    def __init__(self):
        self.profile = tempfile.mkdtemp(prefix="lk-e2e-")
        self.proc = subprocess.Popen(
            [EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
             f"--remote-debugging-port={PORT}", "--user-data-dir=" + self.profile, "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        targets = None
        for _ in range(60):
            try:
                targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=2))
                if targets:
                    break
            except Exception:
                time.sleep(0.2)
        page = next(t for t in targets if t.get("type") == "page")
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=30)
        self.n = 0
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Page.addScriptToEvaluateOnNewDocument", {
            "source": "window.__lkErrors=[];window.addEventListener('error',e=>window.__lkErrors.push(String(e.message)));"
                      "window.addEventListener('unhandledrejection',e=>window.__lkErrors.push(String(e.reason)));"
        })

    def send(self, method, params=None):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method}: {msg['error']}")
                return msg.get("result", {})

    def js(self, expr):
        r = self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError("JS exception: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:500])
        return r.get("result", {}).get("value")

    def wait(self, expr, timeout=6):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.js(expr):
                    return True
            except Exception:
                pass
            time.sleep(0.15)
        return False

    def open(self, path: Path, hash_part: str = "", width=1440, height=1000, mobile=False):
        self.send("Emulation.setDeviceMetricsOverride", {
            "width": width, "height": height, "deviceScaleFactor": 1,
            "mobile": bool(mobile),
        })
        url = path.as_uri() + (("#" + hash_part) if hash_part else "")
        self.send("Page.navigate", {"url": url})
        assert self.wait("document.readyState === 'complete' && !!document.getElementById('app') && document.querySelectorAll('.shell').length === 1"), path.name
        time.sleep(0.2)

    def click(self, selector):
        ok = self.js(f"""(() => {{ const el = document.querySelector({json.dumps(selector)});
            if (!el) return false; el.click(); return true; }})()""")
        if not ok:
            raise AssertionError(f"selector not found: {selector}")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        self.proc.terminate()
        try:
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()
        shutil.rmtree(self.profile, ignore_errors=True)


def check_errors(browser, where):
    errs = browser.js("JSON.stringify(window.__lkErrors || [])")
    assert errs == "[]", f"{where}: JS errors: {errs}"


def main():
    browser = Browser()
    try:
        files = sorted(DIST.glob("*.html"))
        assert len(files) == 3, f"expected 3 html files, got {len(files)}"
        for path in files:
            browser.open(path)
            assert browser.js("document.title.includes('Learn Kit')")
            assert browser.js("document.querySelectorAll('.nav-btn').length") == 7
            assert "0 / 4" in browser.js("document.querySelector('.side-progress strong').textContent")
            check_errors(browser, path.name + " overview")

        gpu = DIST / "gpu-vram-bandwidth.html"
        browser.open(gpu)
        # diagnose: answer Q1 correctly (A), Q3 wrongly (C), then overview
        browser.click('[data-view="diagnose"]')
        assert browser.wait("document.querySelectorAll('.question').length === 4")
        browser.click('[data-action="choice"][data-qid="Q1"][data-choice="A"]')
        assert browser.wait("document.querySelector('#q-Q1 .feedback.ok') !== null")
        browser.click('[data-action="choice"][data-qid="Q3"][data-choice="C"]')
        assert browser.wait("document.querySelector('#q-Q3 .feedback.bad') !== null")
        check_errors(browser, "diagnose")
        # practice Q2 numeric
        browser.click('[data-view="practice"]')
        assert browser.wait("document.querySelectorAll('.question').length === 3")
        browser.js("""(() => { const f = document.querySelector('form[data-qid="Q2"]');
            f.querySelector('[name="answer"]').value = '26'; f.requestSubmit(); })()""")
        assert browser.wait("document.querySelector('#q-Q2 .feedback.ok') !== null")
        # posttest Q6 rubric
        browser.click('[data-view="posttest"]')
        assert browser.wait("document.querySelectorAll('.question').length === 4")
        browser.js("""(() => { const f = document.querySelector('form[data-qid="Q6"]');
            for (const s of f.querySelectorAll('select[data-criterion]')) s.value = '2';
            f.requestSubmit(); })()""")
        assert browser.wait("document.querySelector('#q-Q6 .feedback.neutral') !== null")
        assert browser.wait("document.querySelector('#q-Q6 .q-actions') !== null")
        check_errors(browser, "practice/posttest")
        state = json.loads(browser.js(f"localStorage.getItem('learnkit-blueprint:gpu-vram-bandwidth')"))
        assert state["responses"]["Q1"]["correct"] is True
        assert state["responses"]["Q3"]["correct"] is False
        assert state["responses"]["Q2"]["score"] == 1
        assert state["responses"]["Q6"]["score"] == 1
        assert "N1" in state["reviews"]

        # module + activity toggle
        browser.click('[data-view="roadmap"]')
        assert browser.wait("document.querySelector('[data-view=\"module\"][data-node=\"N1\"]') !== null")
        browser.click('[data-view="module"][data-node="N1"]')
        assert browser.wait("document.querySelectorAll('.activity-check input').length >= 1")
        browser.click('[data-action="activity-toggle"][data-aid="A1"]')
        state = json.loads(browser.js(f"localStorage.getItem('learnkit-blueprint:gpu-vram-bandwidth')"))
        assert state["activities"]["A1"] is True
        # navigate back to overview & check stored feedback
        browser.click('[data-view="overview"]')
        assert browser.wait("document.querySelector('.metric-strip').textContent.includes('2 / 4')")
        check_errors(browser, "module/overview")
        # reload persistence
        browser.open(gpu)
        assert browser.wait("document.querySelector('.metric-strip').textContent.includes('2 / 4')")
        assert browser.js("document.querySelector('[data-view=\"diagnose\"] .nav-count').textContent") == "2/4"

        # review queue due simulation: set learned_on yesterday, reload #review
        state = json.loads(browser.js(f"localStorage.getItem('learnkit-blueprint:gpu-vram-bandwidth')"))
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        state["reviews"]["N1"]["learned_on"] = yesterday
        state["reviews"]["N1"]["last_on"] = yesterday
        browser.js(f"localStorage.setItem('learnkit-blueprint:gpu-vram-bandwidth', {json.dumps(json.dumps(state, ensure_ascii=False))})")
        browser.js("location.hash = '#review'")
        browser.send("Page.reload", {"ignoreCache": True})
        time.sleep(0.5)
        assert browser.wait("document.querySelectorAll('.review-card').length >= 1")
        assert browser.js("document.body.textContent.includes('显卡显存与带宽')") is True
        browser.click('[data-action="review-pass"][data-node="N1"]')
        state2 = json.loads(browser.js(f"localStorage.getItem('learnkit-blueprint:gpu-vram-bandwidth')"))
        assert state2["reviews"]["N1"]["stage"] == 1

        # theme toggle persists
        before = browser.js("document.documentElement.dataset.theme || ''")
        browser.click('[data-action="theme-toggle"]')
        after = browser.js("document.documentElement.dataset.theme")
        assert after in ("dark", "light") and after != before
        assert browser.js("localStorage.getItem('learnkit-blueprint-theme')") == after
        check_errors(browser, "review/theme")

        # mobile: no document horizontal overflow; screenshot
        browser.open(gpu, width=390, height=844, mobile=True)
        metrics = json.loads(browser.js("JSON.stringify({iw:innerWidth, sw:document.documentElement.scrollWidth, bw:document.body.scrollWidth})"))
        assert metrics["sw"] <= metrics["iw"] and metrics["bw"] <= metrics["iw"], metrics
        assert browser.js("document.querySelectorAll('.nav-btn').length") == 7
        shot = browser.send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})
        (ROOT / "e2e-mobile.png").write_bytes(base64.b64decode(shot["data"]))
        # desktop screenshot
        browser.open(gpu, width=1440, height=1000)
        shot = browser.send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False})
        (ROOT / "e2e-desktop.png").write_bytes(base64.b64decode(shot["data"]))
        check_errors(browser, "mobile")
        # export/import controls: import a wrapper state and verify it replaces local state.
        seed = json.dumps({"blueprint_id": "gpu-vram-bandwidth",
                           "state": {"responses": {}, "reviews": {}, "activities": {"A2": True}}})
        browser.js(f"""(() => {{
          const dt = new DataTransfer();
          dt.items.add(new File([{json.dumps(seed)}], 'progress.json', {{type: 'application/json'}}));
          const inp = document.querySelector('#import-state-file');
          inp.files = dt.files;
          inp.dispatchEvent(new Event('change', {{bubbles: true}}));
          return true;
        }})()""")
        assert browser.wait("JSON.parse(localStorage.getItem('learnkit-blueprint:gpu-vram-bandwidth')).activities.A2 === true")
        assert browser.js("!!document.querySelector('[data-action=\"export-state\"]')") is True
        check_errors(browser, "import/export")
        # adapted legacy HTML pages: appendix nav + preserved content
        for name in ("legacy-excel.html", "legacy-gpu-hardware.html"):
            p = ROOT / "adapted" / name
            if not p.exists():
                continue
            browser.open(p, width=1440, height=1000)
            assert browser.js("document.querySelectorAll('.nav-btn').length") == 8
            browser.click('[data-view="appendices"]')
            assert browser.wait("document.querySelectorAll('.appendix').length >= 6")
            assert browser.js("document.body.textContent.includes('迁移保留的补充内容')") is True
            assert browser.js("document.body.textContent.includes('实战练习')") is True
            check_errors(browser, name)
        print("HTML_E2E_PASS")
    finally:
        browser.close()


if __name__ == "__main__":
    main()
