from __future__ import annotations

import os
from pathlib import Path

from models import FolderNode


class FolderSizeScanner:
    """Scans a root folder recursively and calculates directory sizes."""

    def __init__(self) -> None:
        self._cancel_requested = False

    def cancel(self) -> None:
        """Request cancellation for the ongoing scan."""
        self._cancel_requested = True

    def reset(self) -> None:
        """Reset the cancellation state."""
        self._cancel_requested = False

    def scan(self, root_path: str) -> FolderNode:
        """Build a folder-size tree for the given root directory."""
        self.reset()
        root = Path(root_path)
        if not root.exists() or not root.is_dir():
            raise ValueError("유효한 폴더 경로가 아닙니다.")

        return self._build_node(root, root)

    def _build_node(self, root: Path, folder: Path) -> FolderNode:
        if self._cancel_requested:
            raise RuntimeError("스캔이 취소되었습니다.")

        total_size = 0
        children: list[FolderNode] = []

        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if self._cancel_requested:
                        raise RuntimeError("스캔이 취소되었습니다.")

                    try:
                        if entry.is_symlink():
                            continue

                        if entry.is_dir(follow_symlinks=False):
                            child = self._build_node(root, Path(entry.path))
                            children.append(child)
                            total_size += child.size_bytes
                        elif entry.is_file(follow_symlinks=False):
                            total_size += entry.stat(follow_symlinks=False).st_size
                    except (PermissionError, FileNotFoundError, OSError):
                        continue
        except (PermissionError, FileNotFoundError, OSError):
            pass

        relative_path = "." if folder == root else folder.relative_to(root).as_posix()
        return FolderNode(
            name=folder.name if folder.name else str(folder),
            path=str(folder),
            relative_path=relative_path,
            size_bytes=total_size,
            children=children,
        )
