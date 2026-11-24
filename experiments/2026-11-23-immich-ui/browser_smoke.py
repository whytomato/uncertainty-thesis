"""Exercise the same Edge file picker, observer, HTTP search and album readback on loopback."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
from threading import Thread
from uuid import uuid4

from browser_probe import run

PAGE = """<!doctype html><html lang="en"><body><button id="up">Upload</button>
<div id="other"><svg><title>Uploaded</title></svg><span>another-file.png</span></div>
<div id="row"></div><p id="toast"></p>
<script>
up.onclick=()=>{const input=document.createElement('input');input.type='file';document.body.append(input);
input.onchange=()=>{
 const file=input.files[0], fd=new FormData();fd.append('assetData',file);
 const xhr=new XMLHttpRequest();xhr.open('POST','/api/assets');xhr.responseType='json';
 xhr.onload=()=>{
  row.innerHTML='<span>'+file.name+'</span><svg width="24" height="24"><title>Uploaded</title></svg>';
  if(xhr.response.showToast) setTimeout(()=>{row.replaceChildren();
   toast.textContent='Upload success, refresh the page to see new upload assets.'},120);
 };xhr.send(fd);
};input.click()};
</script></body></html>"""


def main():
    scenarios = ["hit", "miss", "error", "no-toast", "invalid"]
    modes = ["card", "batch", "card", "batch", "batch"]
    expected = ["search_returned", "search_returned", "search_error", "signal_timeout", "search_error"]
    albums = {}
    searches = []
    asset = None

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, data, status=200, html=False):
            raw = data.encode() if html else json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html" if html else "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path.startswith("/api/albums/"):
                return self.reply({"assets": [{"id": x} for x in albums[self.path.split("/")[-1]]]})
            self.reply(PAGE, html=True)

        def do_POST(self):
            nonlocal asset
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.path == "/api/auth/login":
                return self.reply({})
            if self.path == "/api/albums":
                key = str(uuid4())
                albums[key] = []
                return self.reply({"id": key}, 201)
            case = scenarios[len(albums) - 1]
            if self.path == "/api/assets":
                assert b"image/png" in raw and b"research-id" in raw
                asset = str(uuid4())
                return self.reply({"id": asset, "status": "created", "showToast": case != "no-toast"}, 201)
            if self.path == "/api/search/smart":
                assert json.loads(raw) == {"query":"red square", "page":1, "size":20}
                searches.append(case)
                if case == "error":
                    return self.reply({}, 503)
                if case == "invalid":
                    return self.reply({"assets":{"items":[{"filename":"wrong"}]}})
                return self.reply({"assets":{"items":[{"id":asset if case == "hit" else str(uuid4())}]}})
            self.reply({}, 404)

        def do_PUT(self):
            ids = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["ids"]
            assert ids == [asset]
            albums[self.path.split("/")[3]].extend(ids)
            self.reply([{"id": asset, "success": True}])

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "rows.jsonl"
            run(f"http://127.0.0.1:{server.server_port}", "test", "fixture", modes, output, timeout=2000)
            rows = [json.loads(line) for line in output.read_text().splitlines()]
        assert [r["outcome"] for r in rows] == expected, rows
        assert [r["firstHit"] for r in rows] == [True, False, None, None, None]
        assert [r["albumMember"] for r in rows] == [True, False, False, False, False]
        assert [r["addSent"] for r in rows] == [True, False, False, False, False]
        assert searches == ["hit", "miss", "error", "invalid"]
        assert all(r["target"] and r["cardAt"] is not None for r in rows)
        assert all(0 <= r["uploadResponseEnd"] <= r["cardAt"] for r in rows)
        assert rows[3]["toastAt"] is None and rows[3]["searchSentAt"] is None
        for r in rows:
            if r["searchSentAt"] is not None:
                assert r["searchSentAt"] >= r["cardAt"]
                if r["mode"] == "batch":
                    assert r["searchSentAt"] >= r["toastAt"] >= r["cardAt"]
        for case, r in zip(scenarios, rows):
            r["scenario"] = case
        (Path(__file__).parent/"browser-smoke.json").write_text(json.dumps(
            {"scope":"loopback fixture in Chromium; no Immich server or ML", "searchRequests":searches,
             "cases":rows}, indent=2) + "\n", encoding="utf-8")
        print("5 browser trials passed; 4 first searches; 1 selected member")
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    main()

