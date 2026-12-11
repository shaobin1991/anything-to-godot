"""Run an authorized native executable on a new, never-displayed Windows desktop."""
import argparse
import ctypes as c
from ctypes import wintypes as w
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]


class Startup(c.Structure):
    _fields_ = [("cb", w.DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR),
                *[(n, w.DWORD) for n in ("x", "y", "width", "height", "cols", "rows", "fill", "flags")],
                ("show", w.WORD), ("reserved_size", w.WORD), ("reserved_bytes", c.c_void_p),
                ("stdin", w.HANDLE), ("stdout", w.HANDLE), ("stderr", w.HANDLE)]


class Process(c.Structure):
    _fields_ = [("process", w.HANDLE), ("thread", w.HANDLE), ("pid", w.DWORD), ("tid", w.DWORD)]


class BasicLimits(c.Structure):
    _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64), ("flags", w.DWORD),
                ("min_working", c.c_size_t), ("max_working", c.c_size_t), ("active", w.DWORD),
                ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD)]


class JobLimits(c.Structure):
    _fields_ = [("basic", BasicLimits), ("io", c.c_uint64 * 6),
                *[(n, c.c_size_t) for n in ("process_memory", "job_memory", "peak_process", "peak_job")]]


def run(exe, arguments, cwd, output, timeout=60):
    if os.name != "nt":
        raise ValueError("This launcher requires Windows; no visible fallback is provided")
    exe, cwd, output = Path(exe).resolve(strict=True), Path(cwd).resolve(strict=True), Path(output).resolve()
    if not exe.is_file() or not cwd.is_dir() or not 1 <= timeout <= 3600:
        raise ValueError("Expected executable, working directory and timeout 1..3600 seconds")
    if output.exists() or output.is_relative_to(ROOT) or exe.is_relative_to(output):
        raise ValueError("Use a new external evidence directory, separate from the executable")
    output.mkdir(parents=True)
    report = {"status": "failed", "scope": "isolated-desktop-execution", "executable": str(exe),
              "executable_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(), "arguments": arguments,
              "cwd": str(cwd), "switch_desktop_called": False, "foreground_probe_count": 0,
              "foreground_violations": 0, "image_verified": False, "cleanup": "pending"}
    report["started_utc"] = datetime.now(timezone.utc).isoformat()
    inputs = [exe]
    if exe.with_suffix(".pck").is_file():
        inputs.append(exe.with_suffix(".pck"))
    report["input_files"] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}
    environment = dict(os.environ)
    for key, directory in [("APPDATA", "roaming"), ("LOCALAPPDATA", "local")]:
        environment = {k: v for k, v in environment.items() if k.upper() != key}
        destination = output / "user-data" / directory
        destination.mkdir(parents=True)
        environment[key] = str(destination)
    report["user_data_isolation"] = "process-local APPDATA/LOCALAPPDATA; not a security sandbox"
    environment_block = c.create_unicode_buffer("\0".join(
        f"{key}={value}" for key, value in sorted(environment.items(), key=lambda item: item[0].upper())) + "\0\0")
    kernel, user = c.WinDLL("kernel32", use_last_error=True), c.WinDLL("user32", use_last_error=True)

    def api(dll, name, result, *args):
        fn = getattr(dll, name)
        fn.restype, fn.argtypes = result, list(args)
        return fn

    create_desktop = api(user, "CreateDesktopW", w.HANDLE, w.LPCWSTR, w.LPCWSTR, c.c_void_p, w.DWORD, w.DWORD, c.c_void_p)
    close_desktop = api(user, "CloseDesktop", w.BOOL, w.HANDLE)
    create_process = api(kernel, "CreateProcessW", w.BOOL, w.LPCWSTR, w.LPWSTR, c.c_void_p, c.c_void_p,
                         w.BOOL, w.DWORD, c.c_void_p, w.LPCWSTR, c.POINTER(Startup), c.POINTER(Process))
    create_job = api(kernel, "CreateJobObjectW", w.HANDLE, c.c_void_p, w.LPCWSTR)
    set_job = api(kernel, "SetInformationJobObject", w.BOOL, w.HANDLE, c.c_int, c.c_void_p, w.DWORD)
    assign = api(kernel, "AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
    resume = api(kernel, "ResumeThread", w.DWORD, w.HANDLE)
    wait = api(kernel, "WaitForSingleObject", w.DWORD, w.HANDLE, w.DWORD)
    exit_code = api(kernel, "GetExitCodeProcess", w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
    terminate = api(kernel, "TerminateProcess", w.BOOL, w.HANDLE, w.UINT)
    close = api(kernel, "CloseHandle", w.BOOL, w.HANDLE)
    foreground = api(user, "GetForegroundWindow", w.HWND)
    window_pid = api(user, "GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
    open_process = api(kernel, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
    in_job = api(kernel, "IsProcessInJob", w.BOOL, w.HANDLE, w.HANDLE, c.POINTER(w.BOOL))
    desktop = job = None
    process = Process()
    try:
        desktop_name = "atg_capture_" + uuid.uuid4().hex
        desktop = create_desktop(desktop_name, None, None, 0, 0x10000000, None)
        if not desktop:
            raise c.WinError(c.get_last_error())
        report["desktop"] = desktop_name
        job = create_job(None, None)
        limits = JobLimits()
        limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not job or not set_job(job, 9, c.byref(limits), c.sizeof(limits)):
            raise c.WinError(c.get_last_error())
        # A suspended child is assigned to the owned job before any application code runs.
        with (output / "process.log").open("wb") as log:
            import msvcrt
            handle = msvcrt.get_osfhandle(log.fileno())
            os.set_handle_inheritable(handle, True)
            startup = Startup()
            startup.cb, startup.desktop, startup.flags = c.sizeof(Startup), desktop_name, 0x100
            startup.stdout = startup.stderr = handle
            command = c.create_unicode_buffer(subprocess.list2cmdline([str(exe), *arguments]))
            if not create_process(str(exe), command, None, None, True, 0x08000404, environment_block,
                                  str(cwd), c.byref(startup), c.byref(process)):
                raise c.WinError(c.get_last_error())
            report["pid"] = process.pid
            if not assign(job, process.process) or resume(process.thread) == 0xFFFFFFFF:
                raise c.WinError(c.get_last_error())
            deadline = time.monotonic() + timeout
            while True:
                pid = w.DWORD()
                window_pid(foreground(), c.byref(pid))
                owned = pid.value == process.pid
                if pid.value and not owned:
                    other = open_process(0x1000, False, pid.value)
                    if other:
                        member = w.BOOL()
                        try:
                            owned = bool(in_job(other, job, c.byref(member)) and member.value)
                        finally:
                            close(other)
                report["foreground_probe_count"] += 1
                report["foreground_violations"] += int(owned)
                if owned:
                    raise RuntimeError("Owned process appeared on the interactive foreground")
                state = wait(process.process, 50)
                if state == 0:
                    code = w.DWORD()
                    if not exit_code(process.process, c.byref(code)):
                        raise c.WinError(c.get_last_error())
                    report["returncode"] = code.value
                    report["status"] = "exited" if code.value == 0 else "failed"
                    break
                if state != 258:
                    raise c.WinError(c.get_last_error())
                if time.monotonic() >= deadline:
                    raise TimeoutError("Owned process exceeded the capture timeout")
    except (OSError, RuntimeError) as error:
        report["error"] = str(error)
    finally:
        if process.process and wait(process.process, 0) == 258:
            terminate(process.process, 1)
            wait(process.process, 5000)
        if job:
            close(job)  # Terminates remaining descendants owned by this run only.
        for handle in (process.thread, process.process):
            if handle:
                close(handle)
        report["cleanup"] = "completed" if not desktop or close_desktop(desktop) else "failed"
        if report["cleanup"] != "completed":
            report["status"] = "failed"
        report["inputs_preserved"] = all(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()
                                         == report["input_files"][str(path)] for path in inputs)
        if not report["inputs_preserved"]:
            report["status"] = "failed"
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        (output / "launch.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", required=True, type=Path)
    parser.add_argument("--cwd", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    arguments = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
    try:
        report = run(args.exe, arguments, args.cwd, args.output, args.timeout)
        print(json.dumps(report))
        return 0 if report["status"] == "exited" else 1
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
