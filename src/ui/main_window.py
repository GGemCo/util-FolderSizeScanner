from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, Optional

from comparator import ComparisonResult, SnapshotComparator
from models import FolderNode, SnapshotData
from scanner import FolderSizeScanner
from storage import SnapshotStorage
from utils import format_delta, format_size


class FolderSizeApp:
    """Main GUI window for scanning, saving, and comparing folder sizes."""

    def __init__(self, master: tk.Tk) -> None:
        self.master = master
        self.master.title("폴더 용량 트리 뷰어")
        self.master.geometry("1250x760")
        self.master.minsize(980, 620)

        self.scanner = FolderSizeScanner()
        self.scan_thread: Optional[threading.Thread] = None

        self.root_node: Optional[FolderNode] = None
        self.current_root_path: str = ""
        self.loaded_snapshot: Optional[SnapshotData] = None
        self.comparison_result: Optional[ComparisonResult] = None

        self.sort_mode = tk.StringVar(value="desc")
        self.path_var = tk.StringVar()
        self.status_var = tk.StringVar(value="폴더를 선택한 뒤 스캔을 시작하세요.")
        self.compare_var = tk.StringVar(value="비교 스냅샷: 없음")
        self.selected_sum_var = tk.StringVar(value="선택 합계: 0 B")

        self._tree_item_to_node: Dict[str, FolderNode] = {}

        self._build_ui()

    def _build_ui(self) -> None:
        container = ttk.Frame(self.master, padding=12)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=1)

        top_frame = ttk.Frame(container)
        top_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top_frame.columnconfigure(1, weight=1)

        ttk.Label(top_frame, text="대상 폴더").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(top_frame, textvariable=self.path_var).grid(row=0, column=1, sticky="ew")
        ttk.Button(top_frame, text="찾아보기", command=self.choose_folder).grid(row=0, column=2, padx=(8, 0))
        ttk.Button(top_frame, text="스캔 시작", command=self.start_scan).grid(row=0, column=3, padx=(8, 0))
        ttk.Button(top_frame, text="취소", command=self.cancel_scan).grid(row=0, column=4, padx=(8, 0))

        option_frame = ttk.Frame(container)
        option_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(option_frame, text="정렬").pack(side="left")
        ttk.Radiobutton(option_frame, text="오름차순", value="asc", variable=self.sort_mode, command=self.refresh_tree).pack(side="left", padx=(10, 4))
        ttk.Radiobutton(option_frame, text="내림차순", value="desc", variable=self.sort_mode, command=self.refresh_tree).pack(side="left", padx=4)

        ttk.Separator(option_frame, orient="vertical").pack(side="left", fill="y", padx=10)
        ttk.Button(option_frame, text="스냅샷 저장", command=self.save_snapshot).pack(side="left", padx=(0, 6))
        ttk.Button(option_frame, text="비교 스냅샷 불러오기", command=self.load_snapshot_for_compare).pack(side="left", padx=6)
        ttk.Button(option_frame, text="비교 해제", command=self.clear_comparison).pack(side="left", padx=6)
        ttk.Label(option_frame, textvariable=self.compare_var).pack(side="left", padx=(12, 0))

        tree_frame = ttk.Frame(container)
        tree_frame.grid(row=2, column=0, sticky="nsew")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            tree_frame,
            columns=("size", "delta", "path"),
            show="tree headings",
            selectmode="extended",
        )
        self.tree.heading("#0", text="폴더명")
        self.tree.heading("size", text="현재 용량")
        self.tree.heading("delta", text="변화량")
        self.tree.heading("path", text="전체 경로")

        self.tree.column("#0", width=300, anchor="w")
        self.tree.column("size", width=140, anchor="e")
        self.tree.column("delta", width=140, anchor="e")
        self.tree.column("path", width=620, anchor="w")

        y_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        bottom_frame = ttk.Frame(container)
        bottom_frame.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.columnconfigure(1, weight=0)

        ttk.Label(bottom_frame, textvariable=self.status_var, anchor="w").grid(row=0, column=0, sticky="ew")
        ttk.Label(bottom_frame, textvariable=self.selected_sum_var, anchor="e").grid(row=0, column=1, sticky="e", padx=(12, 0))

    def choose_folder(self) -> None:
        selected = filedialog.askdirectory(title="용량을 확인할 루트 폴더 선택")
        if selected:
            self.path_var.set(selected)

    def start_scan(self) -> None:
        if self.scan_thread and self.scan_thread.is_alive():
            messagebox.showinfo("안내", "이미 스캔이 진행 중입니다.")
            return

        root_path = self.path_var.get().strip()
        if not root_path:
            messagebox.showwarning("경고", "먼저 폴더를 선택해주세요.")
            return

        if not Path(root_path).is_dir():
            messagebox.showerror("오류", "유효한 폴더를 선택해주세요.")
            return

        self.status_var.set("스캔 중입니다. 폴더 크기에 따라 시간이 걸릴 수 있습니다.")
        self.selected_sum_var.set("선택 합계: 0 B")
        self.tree.delete(*self.tree.get_children())
        self._tree_item_to_node.clear()
        self.root_node = None
        self.current_root_path = root_path
        self.comparison_result = None if self.loaded_snapshot is None else self.comparison_result

        self.scan_thread = threading.Thread(target=self._scan_worker, args=(root_path,), daemon=True)
        self.scan_thread.start()

    def cancel_scan(self) -> None:
        if self.scan_thread and self.scan_thread.is_alive():
            self.scanner.cancel()
            self.status_var.set("스캔 취소를 요청했습니다...")
        else:
            self.status_var.set("진행 중인 스캔이 없습니다.")

    def _scan_worker(self, root_path: str) -> None:
        try:
            node = self.scanner.scan(root_path)
            self.master.after(0, lambda: self._on_scan_success(node))
        except RuntimeError as exc:
            self.master.after(0, lambda: self._on_scan_cancelled(str(exc)))
        except Exception as exc:  # pylint: disable=broad-except
            self.master.after(0, lambda: self._on_scan_error(str(exc)))

    def _on_scan_success(self, node: FolderNode) -> None:
        self.root_node = node

        if self.loaded_snapshot is not None:
            self.comparison_result = SnapshotComparator.compare(node, self.loaded_snapshot)
        else:
            self.comparison_result = None

        self.refresh_tree()
        self.scanner.reset()
        self.status_var.set(f"스캔 완료: {node.path} / 총 용량 {format_size(node.size_bytes)}")

    def _on_scan_cancelled(self, message: str) -> None:
        self.scanner.reset()
        self.status_var.set(message)

    def _on_scan_error(self, message: str) -> None:
        self.scanner.reset()
        self.status_var.set("오류가 발생했습니다.")
        messagebox.showerror("오류", message)

    def save_snapshot(self) -> None:
        if self.root_node is None:
            messagebox.showwarning("경고", "저장할 스캔 결과가 없습니다. 먼저 스캔을 진행해주세요.")
            return

        file_path = filedialog.asksaveasfilename(
            title="스냅샷 저장",
            defaultextension=".json",
            filetypes=[("JSON 파일", "*.json")],
            initialfile="folder_snapshot.json",
        )
        if not file_path:
            return

        snapshot = SnapshotStorage.build_snapshot(self.current_root_path, self.root_node)
        SnapshotStorage.save(snapshot, file_path)
        self.status_var.set(f"스냅샷 저장 완료: {file_path}")

    def load_snapshot_for_compare(self) -> None:
        file_path = filedialog.askopenfilename(
            title="비교 스냅샷 불러오기",
            filetypes=[("JSON 파일", "*.json")],
        )
        if not file_path:
            return

        try:
            snapshot = SnapshotStorage.load(file_path)
        except Exception as exc:  # pylint: disable=broad-except
            messagebox.showerror("오류", f"스냅샷을 불러오지 못했습니다.\n{exc}")
            return

        self.loaded_snapshot = snapshot
        self.compare_var.set(
            f"비교 스냅샷: {snapshot.scanned_at} / {snapshot.root_path}"
        )

        if self.root_node is not None:
            self.comparison_result = SnapshotComparator.compare(self.root_node, snapshot)
            self.refresh_tree()

        self.status_var.set("비교 스냅샷을 불러왔습니다. 이후 스캔 결과와 변화량을 비교합니다.")

    def clear_comparison(self) -> None:
        self.loaded_snapshot = None
        self.comparison_result = None
        self.compare_var.set("비교 스냅샷: 없음")
        self.refresh_tree()
        self.status_var.set("비교 상태를 해제했습니다.")

    def refresh_tree(self) -> None:
        if self.root_node is None:
            return

        self.tree.delete(*self.tree.get_children())
        self._tree_item_to_node.clear()
        self._insert_node("", self.root_node)

        root_items = self.tree.get_children("")
        if root_items:
            self.tree.item(root_items[0], open=True)

    def _insert_node(self, parent_id: str, node: FolderNode) -> None:
        delta_text = self._get_delta_text(node)
        item_id = self.tree.insert(
            parent_id,
            "end",
            text=node.name,
            values=(format_size(node.size_bytes), delta_text, node.path),
            open=False,
        )
        self._tree_item_to_node[item_id] = node

        reverse = self.sort_mode.get() == "desc"
        sorted_children = sorted(
            node.children,
            key=lambda child: (child.size_bytes, child.name.lower()),
            reverse=reverse,
        )
        for child in sorted_children:
            self._insert_node(item_id, child)

    def _get_delta_text(self, node: FolderNode) -> str:
        if self.comparison_result is None:
            return "-"

        delta = self.comparison_result.deltas.get(node.relative_path, node.size_bytes)
        return format_delta(delta)

    def on_tree_select(self, _event: tk.Event) -> None:
        selected_items = self.tree.selection()
        if not selected_items:
            self.selected_sum_var.set("선택 합계: 0 B")
            return

        total = 0
        for item_id in selected_items:
            node = self._tree_item_to_node.get(item_id)
            if node is not None:
                total += node.size_bytes

        self.selected_sum_var.set(
            f"선택 합계: {format_size(total)} / 선택 개수: {len(selected_items)}"
        )

        if len(selected_items) == 1:
            item_id = selected_items[0]
            node = self._tree_item_to_node.get(item_id)
            if node is not None:
                delta_text = self._get_delta_text(node)
                self.status_var.set(
                    f"선택됨: {node.path} / 현재 용량: {format_size(node.size_bytes)} / 변화량: {delta_text}"
                )
        else:
            self.status_var.set("여러 폴더가 선택되었습니다. Ctrl 키로 다중 선택 합계를 확인할 수 있습니다.")
