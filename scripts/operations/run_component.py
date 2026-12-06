"""Task Scheduler entry point using the installed runtime and settings."""

import json
import os
import sys
from pathlib import Path

COMMANDS = {
    "notifications": "send_pending_notifications",
    "password-resets": "send_password_reset_emails",
    "due": "send_due_evaluation_notifications",
}


def run(plan_file, component):
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    release = Path(plan["release"])
    backend = release / "package/backend"
    os.chdir(backend)
    sys.path[:0] = [str(backend), str(release / "site-packages"), str(Path(__file__).parent)]
    os.environ["ASSESS_CONFIG_FILE"] = plan["configuration"]
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_production"
    if component == "api":
        from waitress_service import serve

        serve(plan_file.parent / "api.stop")
    elif (plan_file.parent / "workers.enabled").is_file():
        import django
        from django.core.management import call_command

        django.setup()
        call_command(COMMANDS[component])


if __name__ == "__main__":
    try:
        run(Path(sys.argv[1]), sys.argv[2])
    except (Exception, KeyboardInterrupt):
        sys.exit(1)
