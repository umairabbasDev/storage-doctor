"""Size formatting helpers."""

from typing import Optional


def human_size(num_bytes: Optional[int]) -> str:
    """Format a byte count with decimal units, as drive vendors do (16 GB)."""
    if num_bytes is None:
        return "—"
    value = float(num_bytes)
    for unit in ("B", "kB", "MB", "GB", "TB"):
        if abs(value) < 1000 or unit == "TB":
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.1f} {unit}"
        value /= 1000
    return f"{value:.1f} PB"


GiB = 1024 ** 3
TiB = 1024 ** 4
MiB = 1024 ** 2
