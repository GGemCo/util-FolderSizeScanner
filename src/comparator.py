from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from models import FolderNode, SnapshotData


@dataclass(slots=True)
class ComparisonResult:
    """Represents delta information between current scan and baseline snapshot."""

    baseline_snapshot: SnapshotData
    deltas: Dict[str, int]


class SnapshotComparator:
    """Compares folder sizes using relative paths from two trees."""

    @staticmethod
    def compare(current_root: FolderNode, baseline: SnapshotData) -> ComparisonResult:
        current_sizes = current_root.flatten_sizes()
        baseline_sizes = baseline.root.flatten_sizes()

        all_keys = set(current_sizes) | set(baseline_sizes)
        deltas = {
            key: current_sizes.get(key, 0) - baseline_sizes.get(key, 0)
            for key in all_keys
        }
        return ComparisonResult(baseline_snapshot=baseline, deltas=deltas)
