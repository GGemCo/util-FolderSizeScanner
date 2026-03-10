from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(slots=True)
class FolderNode:
    """Represents a single folder entry in the scanned directory tree."""

    name: str
    path: str
    relative_path: str
    size_bytes: int
    children: List["FolderNode"] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Serialize the node and its children into a JSON-safe dictionary."""
        return {
            "name": self.name,
            "path": self.path,
            "relative_path": self.relative_path,
            "size_bytes": self.size_bytes,
            "children": [child.to_dict() for child in self.children],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "FolderNode":
        """Deserialize a FolderNode from a dictionary."""
        return cls(
            name=data["name"],
            path=data["path"],
            relative_path=data.get("relative_path", ""),
            size_bytes=int(data["size_bytes"]),
            children=[cls.from_dict(child) for child in data.get("children", [])],
        )

    def flatten_sizes(self) -> Dict[str, int]:
        """Flatten the tree into {relative_path: size_bytes} form."""
        result = {self.relative_path: self.size_bytes}
        for child in self.children:
            result.update(child.flatten_sizes())
        return result


@dataclass(slots=True)
class SnapshotData:
    """Serializable snapshot metadata and folder tree."""

    version: int
    root_path: str
    scanned_at: str
    root: FolderNode

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "root_path": self.root_path,
            "scanned_at": self.scanned_at,
            "root": self.root.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SnapshotData":
        return cls(
            version=int(data.get("version", 1)),
            root_path=data["root_path"],
            scanned_at=data["scanned_at"],
            root=FolderNode.from_dict(data["root"]),
        )
