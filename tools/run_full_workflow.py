#!/usr/bin/env python3
"""Run the documented fresh ten-twin workflow, recording actual stage results."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import selectors
import shlex
import signal
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

STAGES = ["reset", "bootstrap", "reference", "twins", "flightstack", "layers", "datasets", "prototype", "offline", "online"]


def run_stage(root, stage, output, env, *, log_name=None):
    command = ["bash", str(root / "tools/workflow_steps.sh"), stage]
    started = time.monotonic()
    print(f"[{stage}] START: {shlex.join(command)}", flush=True)
    tail = []
    log_path = output / ((log_name or stage) + ".log")
    with log_path.open("wb") as log:
        child = subprocess.Popen(command, cwd=root, env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, start_new_session=True)
        selector = selectors.DefaultSelector()
        selector.register(child.stdout, selectors.EVENT_READ)
        last_notice = started
        try:
            while selector.get_map():
                for key, _ in selector.select(timeout=1):
                    data = os.read(key.fileobj.fileno(), 65536)
                    if not data:
                        selector.unregister(key.fileobj)
                        continue
                    log.write(data)
                    log.flush()
                    tail.extend(data.decode(errors="replace").splitlines())
                    tail = tail[-30:]
                now = time.monotonic()
                if now - last_notice >= 20:
                    print(f"[{stage}] running {now - started:.0f}s | {(tail[-1] if tail else '')[:180]}", flush=True)
                    last_notice = now
            code = child.wait()
        except BaseException:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
            raise
        finally:
            selector.close()
    print(f"[{stage}] {'PASS' if code == 0 else 'FAIL'} exit={code} elapsed={time.monotonic() - started:.1f}s", flush=True)
    if code:
        print("\n".join(tail[-20:]), flush=True)
    return {"stage": stage, "command": command, "returncode": code,
            "elapsed_s": round(time.monotonic() - started, 3), "log": str(log_path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Print stages; do not change files or create logs")
    parser.add_argument("--reset-after", action="store_true", help="Finally remove generated data, binaries and environments, including after failure")
    parser.add_argument("--from", dest="first", choices=STAGES, default="reset", help="Resume at this stage; default starts with full reset")
    parser.add_argument("--through", choices=STAGES, default="online", help="Last stage; default completes Online")
    parser.add_argument("--logs-dir", type=Path, help="External directory for logs; must be outside the bundle")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    stages = STAGES[STAGES.index(args.first):STAGES.index(args.through) + 1]
    if not stages:
        parser.error("--from must precede --through")
    if args.dry_run:
        print(json.dumps({"stages": stages, "reset_after": args.reset_after,
                          "commands": [["bash", str(root / "tools/workflow_steps.sh"), s] for s in stages]}, indent=2))
        return 0
    stamp = datetime.now(ZoneInfo("America/Toronto")).strftime("%Y%m%d_%H%M%S")
    output = (args.logs_dir or root.parent / "_validation" / root.name / (stamp + "_" + str(os.getpid()))).resolve()
    if output == root or output.is_relative_to(root):
        parser.error("Logs must remain outside the bundle so final reset can preserve the test record")
    output.mkdir(parents=True, exist_ok=False)
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("TDDT_") or key in {"PYTHON", "PYTHONPATH", "VIRTUAL_ENV", "GIT_DIR", "GIT_WORK_TREE"}:
            env.pop(key)
    env["TDDT_BOOTSTRAP_PYTHON"] = str(Path(sys.executable).resolve())
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    result = {"schema": "phoenix-full-workflow-test-v1", "bundle": str(root),
              "started_at": stamp, "status": "RUNNING", "requested_stages": stages, "results": []}
    def save():
        (output / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Workflow logs:", output, flush=True)
    save()
    try:
        for stage in stages:
            row = run_stage(root, stage, output, env)
            result["results"].append(row)
            save()
            if row["returncode"]:
                result["status"] = "FAIL"
                result["blocked_stages"] = stages[stages.index(stage) + 1:]
                break
        else:
            result["status"] = "PASS"
    except (KeyboardInterrupt, OSError) as exc:
        result.update(status="INTERRUPTED", error=str(exc))
    finally:
        if args.reset_after:
            result["final_reset"] = run_stage(root, "reset", output, env, log_name="final_reset")
            if result["final_reset"]["returncode"]:
                result["status"] = "FAIL"
        save()
    print("Workflow result:", result["status"], "|", output / "RESULT.json", flush=True)
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
