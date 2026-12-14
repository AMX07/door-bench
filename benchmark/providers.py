"""Shared FastPAN2 client with cached downloads and duplicate submission protection."""
import hashlib
import json
import os
import threading
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
MODEL = "reactor/fast-pan2"
API = "https://api.reactor.inc"


def write(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def transfer(url, method="GET", payload=None, headers=None):
    if not url.startswith("https://"):
        raise ValueError("Expected HTTPS")
    req = Request(url, data=payload, method=method, headers=headers or {})
    with build_opener(NoRedirect).open(req, timeout=120) as response:
        return response.read(), max(5, int(response.headers.get("Retry-After") or 5))


class Reactor:
    def __init__(self):
        self.token = os.getenv("REACTOR_API_KEY") or dotenv_values(ROOT / ".env").get("REACTOR_API_KEY")
        if not self.token:
            raise RuntimeError("Missing Reactor key")
        self.lock = threading.Lock()
        self.next_start = 0
        self.stop = threading.Event()

    def api(self, path, data=None):
        body = json.dumps(data).encode() if data is not None else None
        headers = {"Authorization": "Bearer " + self.token, "Content-Type": "application/json"}
        raw, delay = transfer(API + path, "POST" if body else "GET", body, headers)
        return json.loads(raw), delay

    def submit(self, frame, params, state):
        request = dict(model=MODEL, input=dict(params))
        if frame is not None:
            upload, _ = self.api("/files", {"name": "first.jpg", "size": len(frame), "mime_type": "image/jpeg"})
            transfer(upload["presigned_url"], "PUT", frame, {"Content-Type": "image/jpeg"})
            request["input"]["starting_frame"] = upload["file_id"]
        with self.lock:
            for _ in range(12):
                if self.stop.wait(max(0, self.next_start - time.monotonic())):
                    raise RuntimeError("Batch paused")
                self.next_start = time.monotonic() + 6.1
                # Keep a durable marker for ambiguous POST failures. Never auto-resubmit.
                with state.open("x") as f:
                    json.dump({"status": "submitting"}, f)
                try:
                    job, delay = self.api("/generations", request)
                except HTTPError as exc:
                    if exc.code != 429:
                        raise
                    state.unlink()  # explicit quota rejection, no job accepted
                    self.next_start = time.monotonic() + max(10, int(exc.headers.get("Retry-After") or 10))
                    continue
                remote = job["id"]
                write(state, {"id": remote})
                return remote, delay
            raise RuntimeError("Reactor quota unavailable")

def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def guard(folder, config):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "config.json"
    if path.exists() and read(path) != config:
        raise ValueError(f"Refusing to mix different settings in {folder}")
    write(path, config)


def fast(folder, first, params):
    guard(folder, {"model": MODEL, "input": params,
                   "image_sha256": digest(first) if first is not None else None})
    output = folder / "output.mp4"
    if output.exists():
        return output
    client = Reactor()
    state = folder / "remote.json"
    if state.exists():
        remote, delay = read(state).get("id"), 0
        if not remote:
            raise RuntimeError("Uncertain submission. Reconcile the existing job with Reactor first.")
    else:
        remote, delay = client.submit(first.read_bytes() if first is not None else None, params, state)
    for _ in range(120):
        time.sleep(delay)
        try:
            job, delay = client.api("/generations/" + remote)
        except HTTPError as error:
            if error.code not in (429, 502, 503, 504):
                raise
            delay = max(10, int(error.headers.get("Retry-After") or 10))
            continue
        if job["status"] in ("queued", "running"):
            continue
        if job["status"] != "succeeded":
            raise RuntimeError(f"Reactor job {remote} ended with {job['status']}")
        urls = {f["name"]: f["url"] for f in job["files"]}
        if "result.json" in urls:
            write(folder / "result.json", json.loads(transfer(urls["result.json"])[0]))
        temp = output.with_suffix(".part")
        temp.write_bytes(transfer(urls["output.mp4"])[0])
        temp.replace(output)
        return output
    raise TimeoutError(f"Resume Reactor job {remote} by rerunning the command")
