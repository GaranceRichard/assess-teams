"""Opt-in creation of the initial account through Django's existing command."""

import os
from hashlib import sha256

from config.installation import read_document
from config.installation_paths import overlaps
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management import call_command

# Fingerprint of the public seed_development_users fixture, never a default.
DEVELOPMENT_FIXTURE_SHA256 = "accd8177221cc576e603eeeeba6f697076ee4a14023623783157af63d5c44e7e"


def bootstrap_values(path, settings):
    if not path.is_absolute():
        raise ValueError("Bootstrap requires an absolute private path")
    path = path.resolve()
    document = settings.INSTALLATION
    protected = [
        *document["paths"].values(),
        settings.INSTALLATION_CONFIG_FILE,
        document["http"]["certificate_file"],
        document["http"]["private_key_file"],
        *document["secrets"].values(),
    ]
    if any(overlaps(path, other) for other in protected):
        raise ValueError("Bootstrap file must be separately protected")
    values = read_document(path)
    if type(values) is not dict or set(values) != {"username", "email", "password"}:
        raise ValueError("Invalid bootstrap document")
    username, email, credential = (values[key] for key in ("username", "email", "password"))
    if not all(isinstance(value, str) and value.strip() for value in (username, email, credential)):
        raise ValueError("Missing bootstrap value")
    if (
        username.strip().casefold() in {"admin", "coach", "viewer"}
        or email.strip().casefold().endswith("@assess-teams.local")
        or sha256(credential.encode()).hexdigest() == DEVELOPMENT_FIXTURE_SHA256
    ):
        raise ValueError("Development identity refused")
    return username, email, credential


def ensure_superadmin(path, settings):
    user_model = get_user_model()
    existing = user_model.objects.filter(is_superuser=True)
    if any(
        account.has_usable_password() for account in existing.filter(is_active=True, is_staff=True)
    ):
        return
    if existing.exists():
        raise ValueError("An unusable Superadmin already exists")
    username, email, credential = bootstrap_values(path, settings)
    validate_password(credential, user_model(username=username, email=email))
    # Django's non-interactive command reads the credential from its own
    # process environment. It is never passed to an executable or printed.
    name = "DJANGO_SUPERUSER_PASSWORD"
    previous = os.environ.get(name)
    os.environ[name] = credential
    try:
        call_command(
            "createsuperuser", interactive=False, username=username, email=email, verbosity=0
        )
    finally:
        if previous is None:
            os.environ.pop(name)
        else:
            os.environ[name] = previous
    if not existing.filter(username=username, is_active=True, is_staff=True).exists():
        raise ValueError("Superadmin was not created")
