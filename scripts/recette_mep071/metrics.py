"""Persist redacted raw evidence and compute immutable nearest-rank statistics."""

import json
import math
from collections import defaultdict

from http_client import utc
from inputs import label


class Evidence:
    def __init__(self, permit, name):
        self.stop = permit.root / "STOP-MEP071"
        self.path = permit.root / "preuves" / label(name)
        self.path.parent.mkdir(exist_ok=True)
        if self.path.parent.resolve() != self.path.parent:
            raise ValueError("EVIDENCE_DIRECTORY_ALIAS")
        self.path.mkdir()
        self.stream = None

    def __enter__(self):
        self.stream = (self.path / "events.jsonl").open("x", encoding="utf-8")
        return self

    def __exit__(self, *_):
        self.stream.close()

    def event(self, event):
        self.stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
        self.stream.flush()

    def save(self, name, value):
        with (self.path / f"{label(name)}.json").open("x", encoding="utf-8") as target:
            json.dump(value, target, ensure_ascii=False, indent=2, sort_keys=True)
            target.write("\n")


def percentiles(values):
    ordered = sorted(values)
    count = len(ordered)
    return {
        "n": count,
        "p50_ms": ordered[math.ceil(0.5 * count) - 1] if count else None,
        "p95_ms": ordered[math.ceil(0.95 * count) - 1] if count else None,
        "max_ms": ordered[-1] if count else None,
    }


def summary(calls, seconds, measured_end):
    grouped = defaultdict(list)
    phase_counts = defaultdict(int)
    measured = []
    for row in calls:
        phase_counts[row["phase"]] += 1
        if row["phase"] == "measure":
            measured.append(row)
            if row["elapsed_ms"] is not None:
                grouped[row["kind"], row["outcome"]].append(row["elapsed_ms"])
    success = [row for row in measured if row["outcome"] == "success"]
    mutations = [row for row in success if row["kind"] == "score"]
    counts = defaultdict(int)
    for row in measured:
        counts[row["outcome"]] += 1
    return {
        "counts": dict(counts),
        "phase_counts": dict(phase_counts),
        "mutations": len(mutations),
        "calls_per_second": len(measured) / seconds,
        "mutations_per_second": len(mutations) / seconds,
        "completed_after_window": sum(
            row["finished"] >= measured_end for row in measured
        ),
        "latencies": [
            {"kind": kind, "outcome": outcome, **percentiles(values)}
            for (kind, outcome), values in sorted(grouped.items())
        ],
    }


def common(permit, source):
    return {
        "at_utc": utc(),
        "campaign": permit.campaign,
        "authorization": permit.authorization,
        "candidate_sha": permit.candidate,
        "instrument_sha": source,
        "sqlite_local": True,
    }
