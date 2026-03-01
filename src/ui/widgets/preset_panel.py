"""
Preset panel widget.
Single Responsibility: Manages and displays preset buttons.
"""

from typing import Callable
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PySide6.QtGui import QFont
from src.ui.styles import Styles


class PresetPanel(QWidget):
    """Widget for displaying preset configuration buttons."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._preset_callbacks = {}
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label = QLabel("Quick Presets:")
        label.setFont(QFont("", 11, QFont.Bold))
        
        self.buttons_layout = QHBoxLayout()
        self.buttons_layout.setSpacing(10)
        self.buttons_layout.addStretch()
        
        layout.addWidget(label)
        layout.addLayout(self.buttons_layout)
        self.setLayout(layout)
    
    def add_preset(self, name: str, callback: Callable):
        button = QPushButton(name)
        button.setStyleSheet(Styles.button(
            Styles.ACCENT_BLUE,
            Styles.ACCENT_BLUE_HOVER,
            Styles.ACCENT_BLUE_PRESSED
        ))
        button.clicked.connect(callback)
        
        self.buttons_layout.insertWidget(
            self.buttons_layout.count() - 1,
            button
        )
        
        self._preset_callbacks[name] = callback
