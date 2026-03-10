import tkinter as tk
from tkinter import ttk

from ui.main_window import FolderSizeApp


def main() -> None:
    root = tk.Tk()
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    FolderSizeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
