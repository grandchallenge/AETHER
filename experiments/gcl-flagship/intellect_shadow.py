"""One-shot loopback reference-user probe; no production state or credentials."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
CAPTURE = Path(__file__).with_name("hc-4082-current-observation.json")
NS = "gcl-reference-shadow"
WP = "AETHER-GCL-FLAGSHIP-001-HC-4082"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("intellect", type=Path)
    p.add_argument("--binary", type=Path, default=ROOT / "target/debug/aether_pilot_service")
    args = p.parse_args()
    sys.path[:0] = [str(args.intellect.resolve() / "src"), str(ROOT / "python")]
    from grand_intellect.aether import AetherHttpFabric
    from grand_intellect.model import IntellectEvent
    from aether_sdk.client import AetherClient

    assert not subprocess.check_output(["git", "-C", str(args.intellect), "status", "--porcelain", "--untracked-files=no"], text=True).strip(), "INTELLECT source must be clean"
    captured = json.loads(CAPTURE.read_bytes())
    digest = sha(CAPTURE)
    assert captured["bookended_identity_stable"]
    observed, source = captured["observed"], captured["source"]
    checks = captured["exact_head_checks"]
    assert observed["number"] == 4082 and source["number"] == 1456
    assert source["merged"] and source["merge_commit_sha"] in observed["body"]
    assert all(c["head_sha"] == observed["head_sha"] for c in checks)
    assert len(checks) == 27 and observed["state"] == "open"
    assert sum(c["conclusion"] == "success" for c in checks) == 19
    assert sum(c["conclusion"] == "skipped" for c in checks) == 8
    dsl = (args.intellect / "aether/intellect_v0.aether").read_text()
    print("capture_sha256", digest, flush=True)
    print("intellect_head", subprocess.check_output(["git", "-C", str(args.intellect), "rev-parse", "HEAD"], text=True).strip(), flush=True)
    print("aether_binary_sha256", sha(args.binary), flush=True)
    with tempfile.TemporaryDirectory(prefix="aether-reference-shadow-") as tmp:
        root = Path(tmp)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        token = secrets.token_hex(32)
        secret = root / "shadow.token"
        secret.write_text(token + "\n")
        secret.chmod(0o600)
        config = json.loads((ROOT / "fixtures/deployment/pilot-service.template.json").read_text())
        config["bind_addr"] = f"127.0.0.1:{port}"
        config.pop("database_path")
        config["storage"] = {"kind": "sqlite", "data_root": "data"}
        config["audit_log_path"] = "audit.jsonl"
        auth = config["auth"]["tokens"][0]
        auth.update(principal="gcl-reference-observer", principal_id="principal:gcl-reference-observer", token_id="token:gcl-reference-observer", token_file=secret.name, namespaces=[NS], policy_context={"capabilities": ["intellect.read"], "visibilities": ["intellect"]})
        cfg = root / "config.json"
        cfg.write_text(json.dumps(config))
        cfg.chmod(0o600)
        url = f"http://127.0.0.1:{port}"
        client = AetherClient(url, bearer_token=token, namespace=NS, timeout_seconds=15)
        log = root / "service.log"
        proc = None

        def start():
            nonlocal proc
            with log.open("ab") as f:
                proc = subprocess.Popen([str(args.binary.resolve()), "--config", str(cfg)], stdout=f, stderr=f)
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("isolated AETHER exited during startup")
                try:
                    client.status()
                    return
                except Exception:
                    time.sleep(0.1)
            raise RuntimeError("isolated AETHER readiness timeout")

        def stop():
            nonlocal proc
            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(5)
            proc = None

        try:
            start()
            schema = client.parse_document(dsl)["schema"]
            print("registered_schema_version", schema["version"], flush=True)
            schema_ref = client.register_schema(schema)["schema_ref"]
            client.activate_schema(schema_ref)
            assert client.active_schema_ref() == schema_ref
            fabric = AetherHttpFabric(url, bearer_token=token, namespace=NS, schema_ref=schema_ref)
            fabric.preflight()
            kinds = ["observation.github.publication", "observation.github.source", "observation.github.checks"]
            payloads = [observed, source, {"head_sha": observed["head_sha"], "checks": checks}]
            events = [IntellectEvent(event_type=kind, work_package_id=WP, actor="gcl-reference-observer", payload={"authority_effect": "none", "capture_sha256": digest, "observation": payload}, event_id=f"{digest}:{i}", occurred_at=captured["end_utc"], correlation_id=WP, idempotency_key=digest) for i, (kind, payload) in enumerate(zip(kinds, payloads), 1)]
            print("append_attempt", len(events), "events", flush=True)
            receipt = fabric.append(events)
            print("append_cut", receipt.cut, "replayed", receipt.replayed, flush=True)
            replay = fabric.append(events)
            assert replay.replayed and replay.cut == receipt.cut == 24
            assert receipt.journal_cut == replay.journal_cut
            assert receipt.journal_cut.entry_count == 24
            print("journal_prefix_digest", receipt.journal_cut.prefix_digest, flush=True)
            print("idempotent_replay", replay.replayed, flush=True)
            def compare_history():
                actual = fabric.history(WP)
                assert [e.event_id for e in actual] == [e.event_id for e in events]
                assert [e.payload for e in actual] == [e.payload for e in events]
                assert [e.event_type for e in actual] == kinds
                assert not fabric.history("unrelated-work-package")
                return len(actual)
            print("history_exact", compare_history(), flush=True)
            result = client.run_document(dsl)
            rows = result["query"]["rows"]
            assert len(rows) == len(events)
            assert {r["values"][2]["String"] for r in rows} == set(kinds)
            assert {r["values"][0]["String"] for r in rows} == {WP}
            handles = result["execution"]["trace_handles"]
            assert len(handles) == len(events)
            for binding in handles:
                trace = client.resolve_trace_handle(binding["handle"], verify_replay=True)
                assert trace["digests_verified"] and trace["replay_verified"]
            print("query_rows", len(rows), "verified_trace_handles", len(handles), flush=True)
            stop()
            start()
            assert compare_history() == len(events)
            for binding in handles:
                trace = client.resolve_trace_handle(binding["handle"], verify_replay=True)
                assert trace["digests_verified"] and trace["replay_verified"]
            print("restart_history_exact", len(events), "original_trace_handles_verified", len(handles), flush=True)
            print("PASS: isolated AETHER + actual INTELLECT adapter; no operational authority effect", flush=True)
        except Exception:
            # A failed append may have committed; do not blindly retry. Inspect
            # the isolated journal and retain diagnostic before teardown.
            try:
                print("diagnostic_journal_datoms", len(client.history()["datoms"]), flush=True)
            except Exception:
                pass
            raise
        finally:
            stop()


if __name__ == "__main__":
    main()
