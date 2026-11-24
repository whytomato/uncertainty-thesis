"""Run a single fresh-file trial on an isolated Immich v3.3.6 lab, using Chromium's file picker."""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import urlopen
import uuid
import zlib

import websocket


HERE = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def png(tag):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = (b"\x00" + bytes((220, 30, 30)) * 256) * 256
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", 256, 256, 8, 2, 0, 0, 0))
            + chunk(b"tEXt", b"research-id\0" + tag.encode()) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Page:
    def __init__(self, url):
        self.ws = websocket.create_connection(url, timeout=45, suppress_origin=True)
        self.seq = 0
        self.chooser = None
        self.uploads = []
        self.asset_posts = set()

    def receive(self):
        m = json.loads(self.ws.recv())
        if m.get("method") == "Page.fileChooserOpened":
            self.chooser = m["params"]["backendNodeId"]
        if m.get("method") == "Network.requestWillBeSent":
            q = m["params"]
            if q["request"]["method"] == "POST" and urlsplit(q["request"]["url"]).path == "/api/assets":
                self.asset_posts.add(q["requestId"])
        if m.get("method") == "Network.responseReceived":
            data = m["params"]
            response = data["response"]
            if data["requestId"] in self.asset_posts and data["type"] == "XHR" and response["status"] == 201:
                self.uploads.append(data["requestId"])
        return m

    def cmd(self, method, **params):
        self.seq += 1
        self.ws.send(json.dumps(dict(id=self.seq, method=method, params=params)))
        while True:
            msg = self.receive()
            if msg.get("id") == self.seq:
                if "error" in msg:
                    raise RuntimeError(msg["error"]["message"])
                return msg["result"]

    def js(self, script, *, user_gesture=False):
        r = self.cmd("Runtime.evaluate", expression=script, awaitPromise=True, returnByValue=True, userGesture=user_gesture)
        if "exceptionDetails" in r:
            exc = r["exceptionDetails"]
            raise RuntimeError(exc.get("exception", {}).get("description", exc["text"]))
        return r["result"].get("value")

    def navigate(self, url):
        self.cmd("Page.navigate", url=url)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if self.js("document.readyState === 'complete' && location.protocol.startsWith('http')"):
                return
            time.sleep(.05)
        raise TimeoutError("Page navigation")


def api(page, method, path, payload=None):
    options = dict(method=method, headers={"Content-Type": "application/json"})
    if payload is not None:
        options["body"] = json.dumps(payload)
    return page.js("(async()=>{const r=await fetch(" + json.dumps(path) + "," + json.dumps(options) +
                   ");if(!r.ok) throw Error('HTTP '+r.status); return await r.json()})()")


def trial(page, origin, folder, mode, timeout=20000):
    page.navigate(origin + "/photos")
    # Poll for the hydrated toolbar, before arming the clock.
    button = """Array.from(document.querySelectorAll('button')).find(b =>
        [b.textContent.trim(),b.title,b.getAttribute('aria-label')].includes('Upload') && b.getClientRects().length)"""
    deadline = time.monotonic() + 15
    while not page.js("Boolean(" + button + ")"):
        if time.monotonic() > deadline:
            raise TimeoutError("English Upload button missing")
        time.sleep(.1)
    tag = uuid.uuid4().hex
    file = folder / ("red-" + tag + ".png")
    file.write_bytes(png(tag))
    album = str(uuid.UUID(api(page, "POST", "/api/albums", {"albumName": "ui-probe-" + tag})["id"]))
    opts = dict(filename=file.name, mode=mode, timeout=timeout)
    page.js((HERE / "first_search.js").read_text(encoding="utf-8") +
            "\nwindow.probeResult=armFirstSearch(" + json.dumps(opts) + ");void 0")
    page.chooser = None
    page.asset_posts.clear()
    page.uploads.clear()
    page.cmd("Page.setInterceptFileChooserDialog", enabled=True)
    page.js("(" + button + ").click(); void 0", user_gesture=True)
    while page.chooser is None:
        page.receive()
    page.cmd("DOM.setFileInputFiles", files=[str(file)], backendNodeId=page.chooser)
    row = page.js("window.probeResult")
    ids = row.pop("ids", None)
    row.update(target=None, firstHit=None, albumMember=None, album=album, addSent=False)
    if len(page.uploads) == 1:
        body = page.cmd("Network.getResponseBody", requestId=page.uploads[0])
        asset = json.loads(body["body"])
        if asset.get("status") == "created":
            row["target"] = str(uuid.UUID(asset["id"]))
    if row["target"] is None:
        row["outcome"] = "upload_unverified"
        return row
    if ids is not None:
        row["firstHit"] = row["target"] in ids
        if row["firstHit"]:
            row["addSent"] = True
            added = api(page, "PUT", "/api/albums/" + album + "/assets", {"ids": [row["target"]]})
            if not any(i.get("id") == row["target"] and i.get("success") is True for i in added):
                raise ValueError("Added asset was not acknowledged")
    members = api(page, "GET", "/api/albums/" + album)["assets"]
    row["albumMember"] = any(i["id"] == row["target"] for i in members)
    return row


def run(origin, email, password, modes, output, browser=None, timeout=20000):
    endpoint = urlsplit(origin)
    if endpoint.scheme not in ("http", "https") or not endpoint.hostname or endpoint.path not in ("", "/"):
        raise ValueError("Use an Immich origin without a path")
    exe = browser or os.environ.get("BROWSER_PATH") or (EDGE if Path(EDGE).exists() else shutil.which("chromium"))
    if not exe:
        raise ValueError("Set BROWSER_PATH to a Chromium executable")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        profile = folder / "data"
        with output.open("x", encoding="utf-8") as log:
            proc = subprocess.Popen([exe, "--headless=new", "--disable-gpu", "--disable-extensions", "--no-first-run",
                                     "--remote-debugging-port=0", "--user-data-dir=" + str(profile), "data:text/html,bootstrap"])
            page = None
            try:
                deadline = time.monotonic() + 25
                portfile = profile / "DevToolsActivePort"
                while not portfile.exists():
                    if time.monotonic() > deadline:
                        raise TimeoutError("Chromium debugging port")
                    time.sleep(.1)
                port = portfile.read_text().splitlines()[0]
                while True:
                    with urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as response:
                        tab = next((t for t in json.load(response) if t["type"] == "page" and t["url"].startswith("data:")), None)
                    if tab:
                        page = Page(tab["webSocketDebuggerUrl"])
                        page.ws.settimeout(4)
                        try:
                            page.js("document.readyState")
                            page.ws.settimeout(45)
                            break
                        except websocket.WebSocketTimeoutException:
                            page.ws.close(timeout=1)
                            page = None
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Chromium page did not respond")
                    time.sleep(.25)
                page.cmd("Page.enable")
                page.cmd("Network.enable")
                page.navigate(origin + "/auth/login")
                api(page, "POST", "/api/auth/login", dict(email=email, password=password))
                for mode in modes:
                    row = trial(page, origin.rstrip("/"), folder, mode, timeout)
                    log.write(json.dumps(row, ensure_ascii=False) + "\n")
                    log.flush()
            finally:
                if page:
                    try:
                        page.ws.send(json.dumps(dict(id=page.seq + 1, method="Browser.close")))
                    finally:
                        page.ws.close()
                try:
                    proc.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("origin")
    cli.add_argument("email")
    cli.add_argument("output", type=Path, help="new JSONL path")
    cli.add_argument("--browser")
    args = cli.parse_args()
    run(args.origin, args.email, os.environ["IMMICH_EXPERIMENT_PASSWORD"],
        ["card", "batch", "batch", "card"], args.output, args.browser)

