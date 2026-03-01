#!/usr/bin/env python3
"""
Texture Packer - Main entry point
A PySide6 desktop utility for combining grayscale textures into RGBA format.
"""

import sys
from PySide6.QtWidgets import QApplication
from src.ui.main_window import TexturePackerApp


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    window = TexturePackerApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
