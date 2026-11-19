"""Real-process smoke support. No application or model response is mocked."""
import json
import os
import pathlib
import socket
import subprocess
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = ROOT / "work"
EVIDENCE = WORK / "evidence"
REPOS = WORK / "repos"
RUNTIME = WORK / "runtime"
JAVA = pathlib.Path(os.environ.get(
    "RESEARCH_JAVA_HOME",
    "/Users/whytomato/Documents/Codex/2026-10-08/restapi-ai-agent/work/runtime/jdk-21.0.12.1+1/Contents/Home"
)) / "bin/java"


class Lab:
    def __init__(self, name):
        self.name = name
        self.processes = {}
        self.events = []
        EVIDENCE.mkdir(parents=True, exist_ok=True)

    def start(self, name, command, cwd=None, env=None):
        if name in self.processes and self.processes[name].poll() is None:
            raise RuntimeError(f"{name} already running")
        handle = (EVIDENCE / f"{name}.log").open("a")
        p = subprocess.Popen(
            [str(x) for x in command], cwd=cwd, env=os.environ | (env or {}),
            stdout=handle, stderr=subprocess.STDOUT,
        )
        handle.close()
        self.processes[name] = p
        self.record("process_started", name=name, pid=p.pid, command=list(map(str, command)))
        return p

    def require_free_ports(self, ports):
        for port in ports:
            with socket.socket() as sock:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                sock.bind(("127.0.0.1", port))

    def stop(self, name):
        p = self.processes.get(name)
        if p is not None and p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            self.record("process_stopped", name=name, code=p.returncode)

    def close(self):
        for name in reversed(list(self.processes)):
            self.stop(name)
        self.save()

    def record(self, kind, **data):
        self.events.append({"time": time.time(), "kind": kind, **data})
        self.save()

    def save(self):
        (EVIDENCE / f"{self.name}-results.json").write_text(
            json.dumps(self.events, ensure_ascii=False, indent=2)
        )

    def request(self, method, url, body=None, timeout=180, record=True):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        start = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                status, raw = res.status, res.read().decode()
        except urllib.error.HTTPError as exc:
            with exc:
                status, raw = exc.code, exc.read().decode()
        try:
            content = json.loads(raw)
        except json.JSONDecodeError:
            content = raw
        if record:
            self.record("http", method=method, url=url, request=body, status=status,
                        seconds=round(time.monotonic() - start, 3), response=content)
        return status, content

    def ready(self, url, timeout=120):
        end = time.monotonic() + timeout
        last = None
        while time.monotonic() < end:
            try:
                status, _ = self.request("GET", url, timeout=3, record=False)
                if status == 200:
                    return
                last = status
            except (OSError, TimeoutError) as exc:
                last = str(exc)
            time.sleep(1)
        raise RuntimeError(f"Service did not become ready: {url}: {last}")

    def java(self, service, port, extra=()):
        folder = REPOS / "petclinic" / ("spring-petclinic-" + service)
        jars = list((folder / "target").glob("*.jar"))
        if len(jars) != 1:
            raise RuntimeError(f"Build required: {folder}")
        args = [
            JAVA, "-Xms64m", "-Xmx384m", "-jar", jars[0],
            f"--server.port={port}", "--server.address=127.0.0.1",
            "--spring.config.import=optional:configserver:http://127.0.0.1:18888/",
            "--eureka.client.service-url.defaultZone=http://127.0.0.1:18761/eureka/",
            "--eureka.instance.prefer-ip-address=true",
            "--eureka.instance.ip-address=127.0.0.1",
            "--eureka.instance.lease-renewal-interval-in-seconds=1",
            "--eureka.client.registry-fetch-interval-seconds=1",
            "--eureka.client.initial-instance-info-replication-interval-seconds=1",
            "--management.tracing.enabled=false",
            *extra,
        ]
        return self.start("petclinic-" + service, args, cwd=folder,
                          env={"CONFIG_SERVER_URL": "http://127.0.0.1:18888/"})
