"""Offline entry point for the separate MEP-071 recipe bundle."""

import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from bundle import verify
from inputs import (
    Refusal,
    load_permit,
    positive_id,
    read_json,
    require,
    require_clone,
    under,
)


def parser():
    main = argparse.ArgumentParser(description=__doc__)
    main.add_argument("--manifest-sha256", required=True)
    modes = main.add_subparsers(dest="mode", required=True)
    modes.add_parser("verify")
    modes.add_parser("cases")
    for name in ("inspect", "settings", "inject", "load", "observe", "stop"):
        mode = modes.add_parser(name)
        mode.add_argument("--permit", type=Path, required=True)
        mode.add_argument("--permit-sha256", required=True)
        if name == "stop":
            continue
        mode.add_argument("--evidence", required=True)
        if name != "observe":
            mode.add_argument("--backend", type=Path, required=True)
        if name in {"settings", "inject", "load"}:
            mode.add_argument("--dependencies", type=Path, required=True)
        if name in {"inject", "load", "observe"}:
            mode.add_argument("--plan", type=Path, required=True)
        if name == "inspect":
            mode.add_argument("--full", action="store_true")
        if name == "inject":
            mode.add_argument("--case", required=True)
        if name == "load":
            mode.add_argument("--series", type=int, required=True, choices=(1, 2, 3))
            mode.add_argument("--level", type=int, required=True, choices=(1, 2, 4))
            mode.add_argument("--rep-ref", action="store_true")
        if name == "observe":
            mode.add_argument("--minutes", type=int, required=True)
    return main


def file_plan(args, permit):
    if not hasattr(args, "plan"):
        return None
    path = under(permit.root, args.plan)
    args.plan = path
    return read_json(path)


def stream_observations(args, permit, evidence, plan):
    from http_client import utc
    from observe import sample

    require_clone(permit)
    require(positive_id(args.minutes) <= 240, "OBSERVATION_WINDOW")
    ca_file = under(permit.root, plan["ca"]) if plan.get("ca") else None
    start = time.monotonic()
    for minute in range(args.minutes + 1):
        deadline = start + minute * 60
        while time.monotonic() < deadline:
            if (permit.root / "STOP-MEP071").exists():
                return
            time.sleep(min(0.2, max(0, deadline - time.monotonic())))
        try:
            event = sample(permit, ca_file, plan["pids"], plan["tasks"])
        except (OSError, ValueError):
            event = {"health": None, "gap": True}
        evidence.event(
            dict(event, event="observation", at_utc=utc(), monotonic=time.monotonic())
        )


def execute(args, source):
    from metrics import Evidence, common

    permit = load_permit(args.permit, args.permit_sha256)
    if args.mode == "stop":
        require_clone(permit)
        with (permit.root / "STOP-MEP071").open("x", encoding="ascii") as stop:
            stop.write("stop\n")
        return
    plan = file_plan(args, permit)
    with Evidence(permit, args.evidence) as evidence:
        evidence.save("identity", common(permit, source))
        if args.mode == "inspect":
            from inspect_db import report

            result = report(permit, args.backend, full=args.full)
            evidence.save("inspection", result)
            require(result["ok"], "INTEGRITY_CHECK_FAILED")
        elif args.mode == "settings":
            from inspect_db import django_settings

            result = django_settings(permit, args.backend, args.dependencies)
            evidence.save("settings", result)
            require(result["ok"], "SQLITE_SETTINGS_MISMATCH")
        elif args.mode == "observe":
            stream_observations(args, permit, evidence, plan)
        elif args.mode == "load":
            from campaign import execute as load

            load(args, permit, source, evidence, plan)
        else:
            from scenarios import execute as inject

            inject(args, permit, source, evidence, plan)


def main():
    args = parser().parse_args()
    try:
        source = verify(HERE, args.manifest_sha256)
        if args.mode == "cases":
            from cases import PAIRS
            from scenarios import TECHNICAL

            for name in sorted(PAIRS.keys() | TECHNICAL):
                print(name)
        elif args.mode != "verify":
            execute(args, source)
        print("OK MEP-071")
        return 0
    except KeyboardInterrupt:
        print("STOP MEP-071", file=sys.stderr)
        return 130
    except Exception as error:  # noqa: BLE001 - no private exception details at the CLI boundary
        safe_code = str(error) if isinstance(error, Refusal) else type(error).__name__
        print("REFUSED MEP-071 " + safe_code, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
