"""Exercise the real NTFS policy under the current unelevated Windows token."""

import ctypes
import os
import subprocess
from contextlib import contextmanager
from ctypes import wintypes

import pytest

from tests.distribution_database_helpers import DISTRIBUTION

# The Linux coverage shards require every collected backend test to execute.
__test__ = os.name == "nt"
pytestmark = [pytest.mark.functional, pytest.mark.integration]


def windows_api(library, name, result, *arguments):
    function = getattr(ctypes.WinDLL(library, use_last_error=True), name)
    function.restype = result
    function.argtypes = arguments
    return function


def change_permissions_handle(path):
    open_file = windows_api(
        "kernel32",
        "CreateFileW",
        wintypes.HANDLE,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    )
    handle = open_file(str(path), 0x00060000, 7, None, 3, 0x02000000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return handle


def set_acl(handle, descriptor):
    get_dacl = windows_api(
        "advapi32",
        "GetSecurityDescriptorDacl",
        wintypes.BOOL,
        wintypes.LPVOID,
        ctypes.POINTER(wintypes.BOOL),
        ctypes.POINTER(wintypes.LPVOID),
        ctypes.POINTER(wintypes.BOOL),
    )
    present, defaulted, dacl = wintypes.BOOL(), wintypes.BOOL(), wintypes.LPVOID()
    if not get_dacl(descriptor, ctypes.byref(present), ctypes.byref(dacl), ctypes.byref(defaulted)):
        raise ctypes.WinError(ctypes.get_last_error())
    set_security = windows_api(
        "advapi32",
        "SetSecurityInfo",
        wintypes.DWORD,
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.DWORD,
        *([wintypes.LPVOID] * 4),
    )
    result = set_security(handle, 1, 0x80000004, None, None, dacl, None)
    if result:
        raise ctypes.WinError(result)


@contextmanager
def sealed_acl(path, acl):
    """Keep the original WRITE_DAC handle solely for teardown of a disposable fixture."""
    handle = change_permissions_handle(path)
    get_security = windows_api(
        "advapi32",
        "GetKernelObjectSecurity",
        wintypes.BOOL,
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    )
    convert = windows_api(
        "advapi32",
        "ConvertStringSecurityDescriptorToSecurityDescriptorW",
        wintypes.BOOL,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.LPVOID),
        ctypes.POINTER(wintypes.DWORD),
    )
    original = ctypes.create_string_buffer(65536)
    size, descriptor = wintypes.DWORD(), wintypes.LPVOID()
    try:
        if not get_security(handle, 4, original, len(original), ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not convert(acl, 1, ctypes.byref(descriptor), None):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            set_acl(handle, descriptor)
            yield
        finally:
            set_acl(handle, original)
    finally:
        if descriptor:
            windows_api("kernel32", "LocalFree", wintypes.HANDLE, wintypes.HANDLE)(descriptor)
        windows_api("kernel32", "CloseHandle", wintypes.BOOL, wintypes.HANDLE)(handle)


def operator_sid():
    result = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"], text=True)
    return result.strip().split('","')[1].strip('"')


def guard(runtime, sid, environment):
    environment = environment | {"O08_TEST_RUNTIME": str(runtime), "O08_TEST_SID": sid}
    script = r"""
$ErrorActionPreference = 'Stop'
. .\restore_runtime_guard.ps1
. .\restore_runtime_handles.ps1
$handles = [Collections.Generic.List[IDisposable]]::new()
try {
    Lock-O08Runtime @{runtimeRoot=$env:O08_TEST_RUNTIME} @($env:O08_TEST_SID) $handles
    $item = Join-Path $env:O08_TEST_RUNTIME 'python.exe'
    if ([IO.File]::ReadAllText($item) -ne 'fictitious') { throw 'READ_FAILED' }
    try {
        [IO.Directory]::Move($env:O08_TEST_RUNTIME, ($env:O08_TEST_RUNTIME + '-moved'))
        throw 'MOVE_SUCCEEDED'
    } catch [IO.IOException] {
        Write-Output 'readable-and-locked'
    }
} catch {
    [Console]::Error.WriteLine($_.Exception.Message + [char]10 + $_.ScriptStackTrace)
    exit 1
} finally {
    foreach ($handle in $handles) { $handle.Dispose() }
}
"""
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            script,
        ],
        cwd=DISTRIBUTION,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("permission", ["read-execute", "write-data", "owner-write-dac"])
def test_effective_ntfs_runtime_access(tmp_path, permission):
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    executable = runtime / "python.exe"
    executable.write_text("fictitious", "utf-8")
    sid = operator_sid()
    owner = "(A;;0x1200a9;;;S-1-3-4)" if permission != "owner-write-dac" else ""
    base = "D:P(A;;FA;;;SY)" + owner
    safe = base + f"(A;;0x1200a9;;;{sid})"
    file_acl = safe if permission != "write-data" else base + f"(A;;0x1201bf;;;{sid})"
    with sealed_acl(executable, file_acl), sealed_acl(runtime, safe):
        if permission == "read-execute":
            with pytest.raises(PermissionError):
                executable.open("r+b")
            with pytest.raises(OSError):
                change_permissions_handle(executable)
        elif permission == "write-data":
            with executable.open("r+b") as stream:
                assert stream.read() == b"fictitious"
        result = guard(runtime, sid, dict(os.environ))
        if permission == "read-execute":
            assert result.returncode == 0, result.stderr
            assert result.stdout.strip() == "readable-and-locked"
        else:
            assert result.returncode == 1
            assert "O08_RUNTIME_ACL" in result.stderr
    assert executable.read_text("utf-8") == "fictitious"
