"""Operate the registered processes without killing running requests or workers."""

import http.client
import time
from datetime import UTC, datetime

from cycle_plan import COMPONENTS, DELIVERY, SERVICES, WORKERS
from cycle_windows import CycleError, close_frontend
from diagnostic_http import HttpsProbe, check_health


class Controller:
    def __init__(self, state, plan, scheduler, timeout, ca_file=None):
        self.state = state
        self.plan = plan
        self.scheduler = scheduler
        self.timeout = timeout
        self.ca_file = ca_file
        self.workers = state / "workers.enabled"
        self.api_stop = state / "api.stop"

    def snapshot(self):
        result = self.scheduler.call("snapshot")
        if any(task["active"] > 1 for task in result.values()):
            raise CycleError("duplicate-component")
        return result

    def wait(self, predicate, stage):
        deadline = time.monotonic() + self.timeout
        while True:
            tasks = self.snapshot()
            if predicate(tasks):
                return tasks
            if time.monotonic() >= deadline:
                raise CycleError(stage)
            time.sleep(0.5)

    def probe(self):
        check_health(HttpsProbe(self.plan["origin"], self.ca_file))

    def ensure_ports_closed(self):
        if self.scheduler.call("ports")["occupied"]:
            raise CycleError("port-open")

    def status(self, report, *, services_only=False):
        tasks = self.snapshot()
        report["components"] = tasks
        if not any(task["active"] or task["enabled"] for task in tasks.values()):
            self.ensure_ports_closed()
            return "stopped"
        if services_only:
            if (
                self.workers.exists()
                or not all(
                    tasks[name]["active"] == 1 and tasks[name]["enabled"] for name in SERVICES
                )
                or any(tasks[name]["active"] or tasks[name]["enabled"] for name in WORKERS)
            ):
                raise CycleError("workers-not-suspended-or-service-unavailable")
            self.verify_health()
            return "running-with-workers-suspended"
        if (
            not self.workers.exists()
            or not all(tasks[name]["active"] == 1 for name in SERVICES)
            or not all(tasks[name]["enabled"] and tasks[name]["nextRun"] for name in WORKERS)
        ):
            raise CycleError("service-unavailable")
        for name in WORKERS:
            task = tasks[name]
            if task["lastRun"] and task["code"] and not (task["active"] and task["code"] == 267009):
                raise CycleError("worker-" + name)
        for name in DELIVERY:
            if tasks[name]["active"]:
                continue
            last_run = tasks[name]["lastRun"]
            interval = int(self.plan["tasks"][name]["interval"][2:-1])
            if (
                not last_run
                or (datetime.now(UTC) - datetime.fromisoformat(last_run)).total_seconds()
                > 2 * interval
            ):
                raise CycleError("missed-" + name)
        self.verify_health()
        return "running"

    def verify_health(self):
        try:
            self.probe()
        except (OSError, ValueError, http.client.HTTPException):
            raise CycleError("health") from None

    def start(self, diagnose, report, *, services_only=False):
        previous = self.snapshot()
        if any(task["enabled"] or task["active"] for task in previous.values()):
            raise CycleError("instance-not-stopped")
        self.ensure_ports_closed()
        self.api_stop.unlink(missing_ok=True)
        self.workers.unlink(missing_ok=True)
        try:
            for name in SERVICES:
                self.scheduler.call("enable", name)
                self.scheduler.call("run", name)

            def healthy(tasks):
                if not all(tasks[name]["active"] for name in SERVICES):
                    if any(
                        tasks[name]["lastRun"] != previous[name]["lastRun"]
                        and not tasks[name]["active"]
                        for name in SERVICES
                    ):
                        raise CycleError("service-exited")
                    return False
                try:
                    self.probe()
                except (OSError, ValueError, http.client.HTTPException):
                    return False
                return True

            self.wait(healthy, "startup")
            report["diagnostic"] = diagnose()
            if report["diagnostic"]["status"] != "passed":
                raise CycleError("diagnostic")
            if services_only:
                return self.status(report, services_only=True)
            self.workers.touch(exist_ok=True)
            for name in WORKERS:
                self.scheduler.call("enable", name)
            for name in DELIVERY:
                self.scheduler.call("run", name)
            finished = self.wait(
                lambda tasks: all(
                    tasks[name]["lastRun"] != previous[name]["lastRun"]
                    and not tasks[name]["active"]
                    for name in DELIVERY
                ),
                "first-delivery",
            )
            if any(finished[name]["code"] != 0 for name in DELIVERY):
                raise CycleError("first-delivery")
            return self.status(report)
        except (Exception, KeyboardInterrupt):
            try:
                self.stop(report)
            except (Exception, KeyboardInterrupt):
                report["cleanup"] = "incomplete"
            else:
                report["cleanup"] = "stopped"
            raise

    def stop(self, report):
        initial = self.snapshot()
        self.workers.unlink(missing_ok=True)
        for name in COMPONENTS:
            if initial[name]["enabled"]:
                self.scheduler.call("disable", name)

        sent = False

        def frontend_closed(tasks):
            nonlocal sent
            if not tasks["frontend"]["active"]:
                return True
            if not sent:
                sent = close_frontend(
                    self.plan["tasks"]["frontend"]["executable"], self.plan["adminAddress"]
                )
            return False

        self.wait(frontend_closed, "frontend-drain")
        self.api_stop.touch(exist_ok=True)
        report["components"] = self.wait(
            lambda tasks: not any(task["active"] or task["enabled"] for task in tasks.values()),
            "process-drain",
        )
        self.ensure_ports_closed()
        if any(
            report["components"][name]["code"] != 0
            for name, task in initial.items()
            if task["active"]
        ):
            raise CycleError("unclean-component-exit")
        return "stopped"
