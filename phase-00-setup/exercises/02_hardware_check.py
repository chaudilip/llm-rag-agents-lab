"""
Exercise 2: Hardware check
============================

What this teaches:
    How to inspect a machine's RAM, CPU, GPU, and free disk space using
    nothing but the Python standard library (ctypes, platform, subprocess,
    shutil) -- and how to turn "how much RAM do I have" into a concrete,
    useful decision (which size of local LLM to try in Phase 7).

    Most of this file is already written for you -- read it, since you'll
    reuse these patterns (especially subprocess with graceful failure)
    elsewhere in this repo. The one thing left for you to complete is
    `recommend_models`, a pure function with no OS-specific code at all.

How to run it:
    python phase-00-setup/exercises/02_hardware_check.py

What success looks like:
    - Printed RAM, CPU, GPU, and free disk info for your actual machine.
    - A recommended list of local model names for your RAM.
    - A final line: "All checks passed!" once `recommend_models` is
      implemented correctly (the self-check runs on fixed sample inputs,
      not on your machine's real RAM, so it works the same on any machine).

If this fails:
    - RAM/GPU show as "could not detect" -> the RAM check uses a
      Windows-only API (ctypes + GlobalMemoryStatusEx) and the GPU check
      uses a Windows-only tool (wmic). On non-Windows machines, or on
      newer Windows builds where `wmic` has been removed, both checks fail
      gracefully and print a note instead of crashing -- this is expected
      and does not affect the recommend_models() self-check below.
    - `recommend_models` raises NotImplementedError -> that's the TODO;
      implement it per the table in its docstring.
"""

import ctypes
import os
import platform
import shutil
import subprocess


def get_ram_gb():
    """
    Return total physical RAM in GB as a float, using the Windows API
    GlobalMemoryStatusEx via ctypes. Returns None (instead of raising) on
    any non-Windows OS or if the call fails for any reason.
    """
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        mem_status = MEMORYSTATUSEX()
        mem_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem_status))  # type: ignore[attr-defined]
        return mem_status.ullTotalPhys / (1024 ** 3)
    except (AttributeError, OSError):
        # AttributeError: ctypes.windll only exists on Windows.
        return None


def get_cpu_info():
    """Return a dict describing the CPU: a name string and logical core count."""
    return {
        "processor": platform.processor() or "Unknown",
        "logical_cores": os.cpu_count(),
    }


def get_gpu_names():
    """
    Return a list of GPU / video-controller names using Windows' `wmic`
    command-line tool. Returns an empty list (instead of raising) if `wmic`
    is unavailable -- e.g. on non-Windows OSes, or on Windows builds where
    wmic has been removed.
    """
    try:
        result = subprocess.run(
            ["wmic", "path", "win32_VideoController", "get", "Name"],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )
        lines = [line.strip() for line in result.stdout.splitlines()]
        return [line for line in lines if line and line.lower() != "name"]
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return []


def get_free_disk_gb(path="."):
    """Return free disk space in GB for the drive containing `path`."""
    usage = shutil.disk_usage(path)
    return usage.free / (1024 ** 3)


def recommend_models(ram_gb):
    """
    TODO 2: Given total RAM in GB (a number), return the recommended list of
    local Ollama model names to try in Phase 7, per this table:

        RAM band         Recommended models
        < 8 GB           ["qwen3:1.7b", "gemma3:1b"]
        8-15 GB          ["llama3.2:3b", "qwen3:4b"]
        16-31 GB         ["llama3.1:8b", "qwen3:8b", "gemma3:12b"]
        >= 32 GB         ["qwen3:14b", "gemma3:27b"]

    Bands are inclusive on their lower bound: exactly 8 falls in "8-15",
    exactly 16 falls in "16-31", exactly 32 falls in ">= 32".

    Return the list exactly as written above (same strings, same order).
    """
    raise NotImplementedError("TODO 2: implement recommend_models per the RAM table above")


if __name__ == "__main__":
    print("=== Hardware check ===\n")

    ram_gb = get_ram_gb()
    if ram_gb is not None:
        print(f"RAM: {ram_gb:.1f} GB total")
    else:
        print("RAM: could not detect (Windows-only check; skipping)")

    cpu = get_cpu_info()
    print(f"CPU: {cpu['processor']} ({cpu['logical_cores']} logical cores)")

    gpu_names = get_gpu_names()
    if gpu_names:
        print(f"GPU: {', '.join(gpu_names)}")
    else:
        print("GPU: could not detect (wmic unavailable, or nothing reported)")

    free_gb = get_free_disk_gb()
    print(f"Free disk (current drive): {free_gb:.1f} GB")

    print("\n=== Model recommendation ===")
    if ram_gb is not None:
        models = recommend_models(round(ram_gb))
        print(f"Based on {ram_gb:.1f} GB RAM, try these Ollama models in Phase 7:")
        for m in models:
            print(f"  - {m}")
    else:
        print("Skipping recommendation -- RAM could not be detected on this OS.")

    print("\n=== Self-check (recommend_models) ===")
    assert recommend_models(4) == ["qwen3:1.7b", "gemma3:1b"]
    assert recommend_models(7) == ["qwen3:1.7b", "gemma3:1b"]
    assert recommend_models(8) == ["llama3.2:3b", "qwen3:4b"]
    assert recommend_models(15) == ["llama3.2:3b", "qwen3:4b"]
    assert recommend_models(16) == ["llama3.1:8b", "qwen3:8b", "gemma3:12b"]
    assert recommend_models(31) == ["llama3.1:8b", "qwen3:8b", "gemma3:12b"]
    assert recommend_models(32) == ["qwen3:14b", "gemma3:27b"]
    assert recommend_models(64) == ["qwen3:14b", "gemma3:27b"]
    print("All checks passed!")
