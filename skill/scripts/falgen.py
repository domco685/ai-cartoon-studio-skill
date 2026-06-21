#!/usr/bin/env python3
"""Thin fal.ai client (no SDK) — submit a model job, poll the queue, download result.

Auth: set FAL_KEY in the environment (we load it from the project .env).
Local images are inlined as base64 data URIs so no separate upload step is needed.

Python use:
    from falgen import run, data_uri
    res = run("fal-ai/nano-banana-pro/edit",
              {"prompt": "...", "image_urls": [data_uri("ref.png")]})
    # res is the final JSON; pull media URLs from it

CLI:
    python3 falgen.py <model> <payload.json> [--out out.png]
"""
import base64, json, mimetypes, os, sys, time, urllib.request, urllib.error

QUEUE = "https://queue.fal.run"


def _key():
    k = os.environ.get("FAL_KEY") or os.environ.get("FAL_API_KEY")
    if not k:
        sys.exit("FAL_KEY not set (add it to .env and `set -a; source .env`).")
    return k


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    b = base64.b64encode(open(path, "rb").read()).decode()
    return f"data:{mime};base64,{b}"


def _req(url, method="GET", body=None):
    headers = {"Authorization": f"Key {_key()}"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(r) as resp:
        return json.loads(resp.read().decode())


def run(model, payload, poll=3, timeout=900, verbose=True):
    """Submit to the queue, wait for completion, return the final result JSON."""
    sub = _req(f"{QUEUE}/{model}", "POST", payload)
    status_url = sub.get("status_url") or f"{QUEUE}/{model}/requests/{sub['request_id']}/status"
    resp_url = sub.get("response_url") or f"{QUEUE}/{model}/requests/{sub['request_id']}"
    t0 = time.time()
    while True:
        st = _req(status_url)
        s = st.get("status")
        if s == "COMPLETED":
            return _req(resp_url)
        if s in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal job {s}: {json.dumps(st)[:400]}")
        if time.time() - t0 > timeout:
            raise TimeoutError(f"fal job timed out after {timeout}s (last status {s})")
        if verbose:
            print(f"  ...{s}", flush=True)
        time.sleep(poll)


def media_urls(result):
    """Best-effort extraction of output media URLs from a fal result JSON."""
    urls = []
    def walk(o):
        if isinstance(o, dict):
            if "url" in o and isinstance(o["url"], str):
                urls.append(o["url"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(result)
    return urls


def download(url, out):
    urllib.request.urlretrieve(url, out)
    return out


if __name__ == "__main__":
    model = sys.argv[1]
    payload = sys.argv[2]
    payload = json.load(open(payload)) if os.path.exists(payload) else json.loads(payload)
    out = None
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    res = run(model, payload)
    urls = media_urls(res)
    print(json.dumps({"media": urls}, indent=2))
    if out and urls:
        download(urls[0], out)
        print(f"saved -> {out}")
