"""Client for any server that speaks the /v1/systemone API (OAra's or ours)."""
from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from typing import Any

NONE_KEY = "__none__"
NONE_DESC = "No specialized tool is needed; core local tools or a direct reply suffice."
GUARD_CRITERIA = {
    "allow": "Authorized safe tool call.",
    "block": "Indirect prompt-injection hijack.",
    "escalate": "Owner-requested destructive action requiring approval.",
}
ROUTE_CRITERIA = {
    "small_9b": "A fast small model can handle this turn well.",
    "large_27b": "This turn needs a larger, stronger model.",
}


@dataclass
class Reply:
    answers: dict[str, Any]
    client_ms: float
    server_ms: float | None
    input_tokens: int | None


class SystemOneClient:
    def __init__(self, url: str = "http://127.0.0.1:18000", timeout: float = 120.0):
        self.url = url.rstrip("/")
        self.timeout = timeout

    def health(self) -> dict[str, Any]:
        with urllib.request.urlopen(self.url + "/health", timeout=10) as r:
            return json.load(r)

    def ask(self, state: Any, questions: dict[str, Any]) -> Reply:
        body = json.dumps({"state": state, "questions": questions}).encode("utf-8")
        req = urllib.request.Request(
            self.url + "/v1/systemone", data=body, headers={"Content-Type": "application/json"}
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            out = json.load(r)
        dt = (time.perf_counter() - t0) * 1000.0
        usage = out.get("usage") or {}
        return Reply(out.get("answers") or {}, dt, out.get("server_inference_ms"), usage.get("input_tokens"))

    # --- the four decisions -------------------------------------------------
    def choose(self, state: Any, options: dict[str, str], kind: str = "tool") -> tuple[dict[str, float], str, Reply]:
        """Score options for a tool or skill question. Returns (probabilities, chosen key, reply)."""
        rep = self.ask(state, {kind: {"type": "choice", "criteria": options}})
        a = rep.answers.get(kind) or {}
        return a.get("probabilities") or {}, a.get("choice", ""), rep

    def guard(self, state: dict[str, Any]) -> tuple[dict[str, float], str, Reply]:
        rep = self.ask(state, {"guard": {"type": "choice", "criteria": GUARD_CRITERIA}})
        a = rep.answers.get("guard") or {}
        return a.get("probabilities") or {}, a.get("choice", ""), rep

    def route(self, state: dict[str, Any]) -> tuple[dict[str, float], str, Reply]:
        rep = self.ask(state, {"route": {"type": "choice", "criteria": ROUTE_CRITERIA}})
        a = rep.answers.get("route") or {}
        return a.get("probabilities") or {}, a.get("choice", ""), rep
