"""Regenerate the original LootForge inventory sprites."""

from PySide6.QtWidgets import QApplication

from gui.art import generate_items


if __name__ == "__main__":
    app = QApplication([])
    generate_items()
