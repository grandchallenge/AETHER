"""Local, non-operative WP01 process transport. All decisions are made in Rust."""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import subprocess
from typing import Any
from uuid import uuid4

from .core import Claim, Pattern, TupleRecord


class UnknownOutcome(RuntimeError):
    """Transport failure: retain the exact body for explicit receipt recovery."""

    def __init__(self, body: dict[str, Any]):
        self.body = json.loads(json.dumps(body, allow_nan=False))
        super().__init__(f"request outcome unknown; recover exact request_id {body.get('request_id')}")


class ExperimentalKernelBackend:
    """An isolated local namespace; not a production or multi-tenant endpoint."""

    def __init__(self, executable: str | Path, directory: str | Path):
        self.executable = Path(executable).resolve(strict=True)
        self.directory = Path(directory).resolve(strict=True)
        if not (self.directory / "space-id").is_file():
            raise ValueError("not an initialized experimental space")

    @classmethod
    def create(cls, executable: str | Path, directory: str | Path):
        path = Path(directory)
        path.mkdir(mode=0o700, exist_ok=False)
        (path / "space-id").write_text(uuid4().hex, encoding="ascii")
        return cls(executable, path)

    def request(self, body: dict[str, Any]) -> dict[str, Any]:
        """Raw request/receipt. To recover a lost response, retry the identical body
        with its original request_id. A replayed claim is historical, not fresh."""
        raw = json.dumps(body, allow_nan=False, separators=(",", ":"))
        try:
            p = subprocess.run(
                [str(self.executable), str(self.directory)], input=raw,
                capture_output=True, text=True, timeout=30, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise UnknownOutcome(body) from exc
        try:
            response = json.loads(p.stdout)
        except json.JSONDecodeError as exc:
            raise UnknownOutcome(body) from exc
        if p.returncode != 0 or "error" in response:
            raise RuntimeError(response.get("error", "kernel process failed"))
        return response

    def _mutation(self, op: str, **kwargs):
        return self.request({"op": op, "request_id": uuid4().hex, **kwargs})["result"]

    @staticmethod
    def _record(value: dict[str, Any]) -> TupleRecord:
        return TupleRecord(**{**value, "fields": tuple(value["fields"])})

    def out(self, fields: tuple[Any, ...], *, payload=None, metadata=None) -> TupleRecord:
        return self._record(self._mutation("out", fields=fields,
            payload={} if payload is None else payload,
            metadata={} if metadata is None else metadata))

    def read(self, pattern: Pattern, *, limit=None) -> list[TupleRecord]:
        response = self.request({"op": "read", "pattern": pattern, "limit": limit})
        return [self._record(r) for r in response["result"]]

    def claim(self, pattern: Pattern, *, owner: str, ttl_seconds=None) -> Claim | None:
        result = self._mutation("claim", pattern=pattern, owner=owner,
            ttl_seconds=60 if ttl_seconds is None else ttl_seconds)
        return Claim(**result) if result is not None else None

    def release(self, claim: Claim, *, reason="released") -> None:
        self._mutation("release", claim=asdict(claim), reason=reason)

    def complete(self, claim: Claim, *, result=None) -> TupleRecord:
        return self._record(self._mutation("complete", claim=asdict(claim),
            result={} if result is None else result))

    def explain(self, tuple_id: str) -> dict[str, Any]:
        return self.request({"op": "explain", "tuple_id": tuple_id})["result"]

    def explain_at(self, tuple_id: str, cut: int) -> dict[str, Any]:
        return self.request({"op": "explain", "tuple_id": tuple_id, "at": cut})["result"]

    @classmethod
    def create_semantic(cls, executable: str | Path, directory: str | Path):
        """Fresh isolated WP02 space; never migrate an existing WP01 journal."""
        backend = cls.create(executable, directory)
        (backend.directory / "semantic-mode").write_text("wp02-v1\n", encoding="ascii")
        return backend

    def semantic_report(self, cut: int | None = None) -> dict[str, Any]:
        return self.request({"op": "semantic", "at": cut})["result"]
