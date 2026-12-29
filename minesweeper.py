"""MineSweeper на pygame: точка входа."""
from pathlib import Path

from controller.app import App

VERSION = "0.2"


if __name__ == "__main__":
    App(Path(__file__).resolve().parent, f"MineSweeper {VERSION}").run()
