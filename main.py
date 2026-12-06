import tkinter as tk
from tkinter import messagebox

from app import theme
from app.app_shell import AppShell
from app.db import check_connection, close_connection


def main():
    root = tk.Tk()
    root.withdraw()

    if not check_connection():
        messagebox.showerror(
            "Kết nối thất bại",
            "Không thể kết nối MongoDB Atlas.\n\n"
            "Vui lòng kiểm tra:\n"
            "- Kết nối Internet\n"
            "- Chuỗi MONGO_URI trong file .env\n"
            "- IP Access List trên MongoDB Atlas",
            parent=root,
        )
        close_connection()
        root.destroy()
        return

    root.deiconify()
    theme.configure_styles(root)

    try:
        AppShell(root)
        root.mainloop()
    finally:
        close_connection()


if __name__ == "__main__":
    main()