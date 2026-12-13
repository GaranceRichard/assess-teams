"""Optional independent probes for O03 and restart monitoring."""

import ctypes
import json
import os
import subprocess
import time
from ctypes import wintypes

from http_client import Session
from inputs import label, positive_id, require
from inspect_db import readonly
from peers import emit
from snapshot import queues

WINDOWS = r"""
$ErrorActionPreference = 'Stop'
$ids = @({pids})
$names = @({tasks})
$result = [ordered]@{{
    processes = @($(foreach ($idValue in $ids) {{
        $p = Get-Process -Id $idValue -ErrorAction SilentlyContinue
        if ($null -ne $p) {{
            [ordered]@{{pid=$p.Id; cpu_seconds=$p.CPU; working_set_bytes=$p.WorkingSet64}}
        }}
    }}))
    tasks = @($(foreach ($task in $names) {{
        $info = Get-ScheduledTaskInfo -TaskName $task
        $state = (Get-ScheduledTask -TaskName $task).State.ToString()
        [ordered]@{{task=$task; state=$state; code=$info.LastTaskResult;
            last_utc=$info.LastRunTime.ToUniversalTime().ToString('o');
            next_utc=$info.NextRunTime.ToUniversalTime().ToString('o')}}
    }}))
}}
$result | ConvertTo-Json -Depth 5 -Compress
"""


def windows_status(pids, tasks):
    require(os.name == "nt", "WINDOWS_OBSERVER_REQUIRED")
    names = ", ".join("'" + label(task) + "'" for task in tasks)
    identifiers = ", ".join(str(positive_id(pid)) for pid in pids)
    command = WINDOWS.format(tasks=names, pids=identifiers)
    shell = os.path.join(
        os.environ["SystemRoot"],
        "System32",
        "WindowsPowerShell",
        "v1.0",
        "powershell.exe",
    )
    result = subprocess.run(
        [shell, "-NoProfile", "-NonInteractive", "-Command", command],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=25,
        check=True,
    )
    return dict(json.loads(result.stdout), **host_counters())


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.DWORD),
        ("load", wintypes.DWORD),
        ("physical", ctypes.c_uint64),
        ("available", ctypes.c_uint64),
        ("pagefile", ctypes.c_uint64),
        ("available_pagefile", ctypes.c_uint64),
        ("virtual", ctypes.c_uint64),
        ("available_virtual", ctypes.c_uint64),
        ("extended_virtual", ctypes.c_uint64),
    ]


def host_counters():
    api = ctypes.WinDLL("kernel32", use_last_error=True)

    def times():
        values = [ctypes.c_uint64() for _ in range(3)]
        require(
            api.GetSystemTimes(*(ctypes.byref(value) for value in values)),
            "CPU_COUNTERS",
        )
        return tuple(value.value for value in values)

    before = times()
    time.sleep(0.1)
    idle, kernel, user = (new - old for old, new in zip(before, times(), strict=True))
    memory = MemoryStatus(length=ctypes.sizeof(MemoryStatus))
    require(api.GlobalMemoryStatusEx(ctypes.byref(memory)), "MEMORY_COUNTERS")
    return {
        "cpu_percent": round(100 * (1 - idle / (kernel + user)), 2)
        if kernel + user
        else None,
        "cpu_sample_seconds": 0.1,
        "free_memory_bytes": memory.available,
    }


def sample(permit, ca_file, pids, tasks):
    free = permit.check_space()
    try:
        status, body, _ = Session(permit, ca_file).request(
            "GET", "/api/health/", timeout=10
        )
        health = status == 200 and body == {"status": "ok", "database": "ok"}
    except (OSError, ValueError):
        health = False
    with readonly(permit) as db:
        states = queues(db)
    return {
        "health": health,
        "free_bytes": free,
        "queues": states,
        "windows": windows_status(pids, tasks),
    }


def observer(channel, permit, ca_file, pids, tasks):
    emit(channel, "ready")
    deadline = time.monotonic()
    while True:
        if channel.poll(max(0, deadline - time.monotonic())):
            message = channel.recv()
            if message == "stop":
                return
            if message == "final":
                emit(channel, "end_observation", **sample(permit, ca_file, pids, tasks))
                return
        emit(channel, "observation", **sample(permit, ca_file, pids, tasks))
        deadline += 60
        if deadline <= time.monotonic():
            emit(channel, "observation_gap")
            deadline = time.monotonic() + 60
