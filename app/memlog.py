"""Reads this process's memory use from /proc (Linux only), for the logs."""

_FIELDS = (("VmRSS:", "rss"), ("VmHWM:", "peak"), ("VmSwap:", "swap"))


def describe(status_path="/proc/self/status"):
    try:
        with open(status_path) as f:
            values = dict(line.split(None, 1) for line in f if line.startswith("Vm"))
        return " ".join(f"{label}={int(values[key].split()[0]) / 1024:.1f}MiB" for key, label in _FIELDS)
    except (OSError, KeyError):
        return "memory stats unavailable"


def reset_peak(clear_refs_path="/proc/self/clear_refs"):
    """Restart the peak counter, so the next describe() shows the peak since this call."""
    try:
        with open(clear_refs_path, "w") as f:
            f.write("5")
    except OSError:
        pass


def log(stage):
    print(f"[memory] {stage}: {describe()}", flush=True)
