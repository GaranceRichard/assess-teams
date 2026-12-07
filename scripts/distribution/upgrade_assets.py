"""Stage both asset inventories and update only files owned by the installed releases."""

import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile

from installation_release import reject_link
from package_common import require
from upgrade_release import run_installed

COLLECT = """
from pathlib import Path
import django
from django.conf import settings
from django.core.management import call_command
assert Path(settings.DATABASES["default"]["NAME"]) == Path(sys.argv[2])
assert Path(settings.STATIC_ROOT) == Path(sys.argv[3])
django.setup()
settings.STATIC_ROOT = sys.argv[1]
call_command("collectstatic", interactive=False, verbosity=0)
"""


def collect(release, python, configuration, document, destination):
    destination.mkdir()
    swagger = destination / "swagger-ui"
    shutil.copytree(release / "package/web/static/swagger-ui", swagger)
    run_installed(
        release,
        python,
        configuration,
        COLLECT,
        destination,
        document["sqlite"]["file"],
        document["paths"]["static"],
    )
    return destination


def files(root):
    reject_link(root)
    result = {}
    for path in root.rglob("*"):
        reject_link(path)
        if path.is_file():
            result[path.relative_to(root)] = path
        else:
            require(path.is_dir(), "asset-type")
    return result


def asset_changes(previous, candidate, actual, *, exclusive=False):
    old, new, installed = map(files, (previous, candidate, actual))
    require(not exclusive or installed.keys() == old.keys(), "asset-inventory")
    for name, source in old.items():
        target = installed.get(name)
        require(
            target is not None
            and target.stat().st_nlink == 1
            and source.read_bytes() == target.read_bytes(),
            "asset-drift",
        )
    for name in new.keys() - old.keys():
        destination = actual / name
        require(not destination.exists(), "asset-collision")
        for parent in name.parents:
            target = actual / parent
            require(not target.exists() or target.is_dir(), "asset-parent")
    return old, new


def write_asset(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        shutil.copyfile(source, temporary)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def prepare_assets(previous, candidate, python, configuration, document, stage):
    paths = document["paths"]
    roots = (
        (
            previous / "package/web/frontend",
            candidate / "package/web/frontend",
            paths["frontend"],
            True,
        ),
        (
            collect(previous, python, configuration, document, stage / "static-old"),
            collect(candidate, python, configuration, document, stage / "static-new"),
            paths["static"],
            False,
        ),
    )
    for old, new, actual, exclusive in roots:
        asset_changes(old, new, actual, exclusive=exclusive)
    return roots


def activate_assets(roots):
    for previous, candidate, actual, exclusive in roots:
        old, new = asset_changes(previous, candidate, actual, exclusive=exclusive)
        for name in sorted(old.keys() - new.keys()):
            destination = actual / name
            destination.unlink()
            for parent in name.parents:
                if parent == Path(".") or any((actual / parent).iterdir()):
                    break
                (actual / parent).rmdir()
        for name, source in sorted(new.items()):
            if name not in old or source.read_bytes() != old[name].read_bytes():
                write_asset(source, actual / name)
        asset_changes(candidate, candidate, actual, exclusive=exclusive)
