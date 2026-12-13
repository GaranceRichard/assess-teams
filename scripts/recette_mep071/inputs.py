"""Explicit, fingerprinted consent for one existing local clone or closed copy."""

import ctypes
import hashlib
import ipaddress
import json
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
SOURCE = re.compile(r"[0-9a-f]{40}\Z")


class Refusal(ValueError):
    """A diagnostic safe for the campaign report."""


def require(condition, code):
    if not condition:
        raise Refusal(code)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "DUPLICATE_JSON_FIELD")
        result[key] = value
    return result


def read_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source, object_pairs_hook=unique_object)


def label(value):
    require(isinstance(value, str) and LABEL.fullmatch(value), "INVALID_LABEL")
    return value


def positive_id(value):
    require(type(value) is int and 0 < value < 2**63, "INVALID_ID")
    return value


def under(root, name):
    relative = Path(name)
    require(not (relative.anchor or ".." in relative.parts), "PATH_OUTSIDE_CLONE")
    path = root.joinpath(relative)
    require(path.resolve() == path, "ALIAS_OR_REPARSE_POINT")
    return path


def local_volume(path):
    if os.name != "nt":
        return
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    volume = ctypes.create_unicode_buffer(32768)
    require(
        api.GetVolumePathNameW(str(path), volume, len(volume)), "STORAGE_VOLUME_UNKNOWN"
    )
    require(api.GetDriveTypeW(volume.value) == 3, "LOCAL_FIXED_STORAGE_REQUIRED")


def private_address(address):
    address = ipaddress.ip_address(address)
    networks = (
        "127.0.0.0/8",
        "10.0.0.0/8",
        "172.16.0.0/12",
        "192.168.0.0/16",
        "::1/128",
        "fc00::/7",
    )
    return any(address in ipaddress.ip_network(network) for network in networks)


def https_origin(value):
    url = urlsplit(value)
    require(
        url.scheme == "https"
        and url.hostname
        and url.username is None
        and url.password is None
        and not (url.path or url.query or url.fragment)
        and url.geturl() == value,
        "INVALID_HTTPS_ORIGIN",
    )
    return url


@dataclass(frozen=True)
class Permit:
    root: Path
    database: Path
    configuration: Path | None
    campaign: str
    authorization: str
    candidate: str
    purpose: str
    organizations: tuple
    origin: str | None
    address: str | None
    free_bytes: int
    file_identity: tuple

    def check_database(self):
        require(self.database.resolve() == self.database, "DATABASE_PATH_CHANGED")
        state = self.database.stat()
        require((state.st_dev, state.st_ino) == self.file_identity, "DATABASE_REPLACED")

    def check_space(self):
        free = shutil.disk_usage(self.database.parent).free
        require(free >= self.free_bytes, "INSUFFICIENT_SPACE")
        return free


def load_permit(path, expected):
    require(path.is_absolute() and path == path.resolve(), "PERMIT_PATH")
    require(not str(path).startswith(("//", "\\\\")), "LOCAL_STORAGE_REQUIRED")
    require(SHA.fullmatch(expected) and digest(path) == expected, "PERMIT_SHA256")
    data = read_json(path)
    purpose = data["purpose"]
    require(
        data["version"] == 1 and purpose in {"fictional-clone", "closed-copy"},
        "PERMIT_PURPOSE",
    )
    require(SOURCE.fullmatch(data["candidate"]), "CANDIDATE_SHA")
    root = path.parent
    database = under(root, data["database"])
    require(database.is_file(), "DATABASE_MISSING")
    local_volume(database)
    with database.open("rb") as stream:
        require(stream.read(16) == b"SQLite format 3\0", "SQLITE_HEADER")
    state = database.stat()
    organizations = tuple(positive_id(org) for org in data["organizations"])
    require(
        organizations and len(set(organizations)) == len(organizations), "ORGANIZATIONS"
    )
    origin = address = configuration = None
    if purpose == "fictional-clone":
        require(
            data.get("isolated") is True and data.get("fictional") is True,
            "CLONE_AUTHORIZATION",
        )
        configuration = under(root, data["configuration"])
        require(
            configuration.is_file()
            and read_json(configuration)["sqlite"]["file"] == str(database),
            "CONFIGURATION_DATABASE_MISMATCH",
        )
        origin = data["origin"]
        require(
            read_json(configuration)["http"]["origin"] == origin,
            "CONFIGURATION_ORIGIN_MISMATCH",
        )
        https_origin(origin)
        address = data["address"]
        require(private_address(address), "PRIVATE_ADDRESS_REQUIRED")
        require(positive_id(data["minimum_free_bytes"]) > 0, "DISK_RESERVE_REQUIRED")
    return Permit(
        root,
        database,
        configuration,
        label(data["campaign"]),
        label(data["authorization"]),
        data["candidate"],
        purpose,
        organizations,
        origin,
        address,
        data.get("minimum_free_bytes", 0),
        (state.st_dev, state.st_ino),
    )


def require_clone(permit):
    require(permit.purpose == "fictional-clone", "FICTIONAL_CLONE_REQUIRED")
    permit.check_database()
    permit.check_space()
