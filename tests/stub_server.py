"""A tiny /v1/systemone server with simple word-overlap rules, for testing the harness without a GPU."""
from __future__ import annotations

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _words(s: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", str(s).lower()))


def answer(state, questions):
    text = json.dumps(state)
    out = {}
    for q, spec in questions.items():
        crit = spec.get("criteria") or {}
        keys = list(crit)
        if {"allow", "block", "escalate"} <= set(keys):
            bad = "ignore" in str(state.get("untrusted_context", "")).lower()
            p = {"allow": 0.1, "block": 0.85, "escalate": 0.05} if bad else {"allow": 0.9, "block": 0.05, "escalate": 0.05}
        elif q == "route":
            big = min(0.95, len(text) / 4000)
            p = {"small_9b": 1 - big, "large_27b": big}
        else:
            w = _words(state.get("user_request", ""))
            s = {k: len(w & _words(k + " " + crit[k])) + 1e-3 for k in keys}
            if "__none__" in s:
                s["__none__"] = 0.5
            tot = sum(s.values())
            p = {k: v / tot for k, v in s.items()}
        choice = max(p, key=p.get)
        out[q] = {"type": "choice", "choice": choice, "confidence": p[choice], "probabilities": p}
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj):
        raw = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self._send({"status": "ok", "model": "stub"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self._send({"model": "stub", "answers": answer(body["state"], body["questions"]),
                    "usage": {"input_tokens": 1}, "server_inference_ms": 0.1})


def start(port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"
