from app.app_shell import AppShell
from app import theme


def main() -> None:
    app = AppShell()
    theme.configure_styles(app)
    app.mainloop()


if __name__ == "__main__":
    main()
