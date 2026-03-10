from __future__ import annotations


def format_size(size_bytes: int) -> str:
    """Convert a byte count into a human-readable size string."""
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(size_bytes)
    unit_index = 0

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{int(size)} {units[unit_index]}"
    return f"{size:.2f} {units[unit_index]}"


def format_delta(delta_bytes: int) -> str:
    """Format a delta value with sign and human-readable unit."""
    if delta_bytes == 0:
        return "0 B"

    sign = "+" if delta_bytes > 0 else "-"
    return f"{sign}{format_size(abs(delta_bytes))}"
