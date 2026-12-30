"""Run one isolated SMTP card with only its own child processes."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from pathlib import Path

PYTHON = [sys.executable, "-I", "-S", "-B", "-u"]


def check_job(args):
    sys.path[:0] = [args.backend, args.dependencies]
    import django

    django.setup()
    from django.conf import settings
    from django.db import connections
    from django.utils import timezone
    from identities.password_models import PasswordResetDelivery
    from notifications.eligibility import delivery_candidates
    from notifications.models import EmailNotification

    with args.database.open("rb") as stream:
        if (
            args.database.resolve(strict=True) != args.database
            or Path(settings.DATABASES["default"]["NAME"]) != args.database
            or hashlib.file_digest(stream, "sha256").hexdigest() != args.sha256.lower()
            or settings.EMAIL_HOST != "127.0.0.1"
            or not settings.EMAIL_USE_SSL
            or settings.EMAIL_HOST_USER
            or settings.EMAIL_DELIVER_ON_COMMIT
        ):
            raise SystemExit("clone_mismatch")
    if args.job.startswith("password-"):
        rows = PasswordResetDelivery.objects.all()
        field = "email"
        command = "send_password_reset_emails"
    else:
        rows = delivery_candidates(EmailNotification.objects.all())
        field = "recipient"
        command = "send_pending_notifications"
    pending = list(rows.filter(state__in=("pending", "retry", "sending"))[:2])
    if (
        len(pending) != 1
        or str(pending[0].pk) != args.job.removeprefix("password-")
        or pending[0].state == "sending"
        or pending[0].next_attempt_at > timezone.now()
    ):
        raise SystemExit("job_mismatch")
    connections.close_all()
    return command, getattr(pending[0], field), settings.EMAIL_PORT, rows.filter(pk=pending[0].pk)


@contextmanager
def child(argv, **kwargs):
    with subprocess.Popen(PYTHON + argv, **kwargs) as process:
        try:
            yield process
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)


def record(event, process, *values):
    print(datetime.now(UTC).isoformat(), event, process.pid, *values, flush=True)


def run(args):
    command, recipient, port, row = check_job(args)
    relay = Path(__file__).with_name("relais.py")
    options = [relay, args.card, str(port), args.certificate, args.key, recipient, args.job]
    worker = [
        "-c",
        "import sys; sys.path[:0]=sys.argv[1:3]; "
        "from django.core.management import execute_from_command_line; "
        "execute_from_command_line(['manage.py',sys.argv[3]])",
        args.backend,
        args.dependencies,
        command,
    ]
    with ExitStack() as stack:
        server = stack.enter_context(child(options, stdout=subprocess.PIPE))
        first = None
        barrier = False
        for line in server.stdout:
            print(line.decode("ascii").strip(), flush=True)
            event = json.loads(line)["event"]
            if event == "ready":
                first = stack.enter_context(child(worker))
                record("worker", first)
            if (args.card, event) in (("hold", "reserved"), ("stop", "received")):
                state = row.values_list("state", "attempts").get()
                if first.poll() is not None or state[0] != "sending":
                    raise SystemExit("missed_barrier")
                record("sending", first, state[1])
                if args.card == "stop":
                    first.terminate()
                    if first.wait(timeout=4) == 0:
                        raise SystemExit("missed_stop")
                    record("terminated", first, first.returncode)
                else:
                    with child(worker) as second:
                        record("worker", second)
                        if second.wait(timeout=5) or first.poll() is not None:
                            raise SystemExit("missed_overlap")
                    if row.values_list("state", "attempts").get() != state:
                        raise SystemExit("claim_changed")
                barrier = True
        if server.wait(timeout=5) or not first:
            raise SystemExit("relay_failed")
        if args.card in ("stop", "hold") and not barrier:
            raise SystemExit("missing_barrier")
        if args.card != "stop" and first.wait(timeout=15):
            raise SystemExit("worker_failed")
        record("finished", first, row.values_list("state", "attempts", "error_code").first())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("backend")
    parser.add_argument("dependencies")
    parser.add_argument("database", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("certificate")
    parser.add_argument("key")
    parser.add_argument("job")
    parser.add_argument("card")
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_production"
    try:
        run(parser.parse_args())
    except (OSError, KeyboardInterrupt, subprocess.TimeoutExpired):
        raise SystemExit("aborted") from None
