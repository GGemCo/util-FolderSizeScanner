from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from models import FolderNode, SnapshotData

SNAPSHOT_VERSION = 1


class SnapshotStorage:
    """Handles saving and loading scan snapshots as JSON files."""

    @staticmethod
    def build_snapshot(root_path: str, root_node: FolderNode) -> SnapshotData:
        return SnapshotData(
            version=SNAPSHOT_VERSION,
            root_path=root_path,
            scanned_at=datetime.now().isoformat(timespec="seconds"),
            root=root_node,
        )

    @staticmethod
    def save(snapshot: SnapshotData, file_path: str) -> None:
        path = Path(file_path)
        path.write_text(
            json.dumps(snapshot.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def load(file_path: str) -> SnapshotData:
        path = Path(file_path)
        data = json.loads(path.read_text(encoding="utf-8"))
        return SnapshotData.from_dict(data)
