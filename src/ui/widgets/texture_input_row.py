"""
Texture input row widget.
Single Responsibility: Manages a single texture input with file selection, channel, and options.
"""

from pathlib import Path
from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, 
    QComboBox, QCheckBox, QFileDialog, QLabel
)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from src.ui.styles import Styles


class TextureInputRow(QWidget):
    """A widget representing a single texture input row."""
    
    changed = Signal()
    removed = Signal(object)
    
    CHANNELS = ["Red", "Green", "Blue", "Alpha"]
    
    def __init__(self, label: Optional[str] = None, channel: Optional[str] = None, parent=None):
        super().__init__(parent)
        self.file_path: Optional[str] = None
        self._init_ui(label, channel)
    
    def _init_ui(self, label: Optional[str], channel: Optional[str]):
        layout = QHBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if label:
            label_widget = QLabel(label + ":")
            label_widget.setMinimumWidth(100)
            label_widget.setStyleSheet(f"color: {Styles.TEXT_PRIMARY}; font-weight: bold;")
            layout.addWidget(label_widget)
        
        self.file_input = QLineEdit()
        self.file_input.setReadOnly(True)
        self.file_input.setPlaceholderText("No file selected")
        self.file_input.setStyleSheet(Styles.input_field())
        
        browse_btn = QPushButton("Browse")
        browse_btn.setMaximumWidth(80)
        browse_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        browse_btn.clicked.connect(self._browse_file)
        
        self.channel_combo = QComboBox()
        self.channel_combo.addItems(self.CHANNELS)
        if channel and channel in self.CHANNELS:
            self.channel_combo.setCurrentText(channel)
        self.channel_combo.setMaximumWidth(100)
        self.channel_combo.setStyleSheet(Styles.combobox())
        self.channel_combo.currentIndexChanged.connect(self.changed.emit)
        
        self.invert_check = QCheckBox("Invert")
        self.invert_check.setStyleSheet(Styles.checkbox())
        self.invert_check.stateChanged.connect(self.changed.emit)
        
        remove_btn = QPushButton("×")
        remove_btn.setMaximumWidth(30)
        remove_btn.setStyleSheet(Styles.button(Styles.ACCENT_RED, Styles.ACCENT_RED_HOVER))
        remove_btn.setFont(QFont("", 16, QFont.Bold))
        remove_btn.clicked.connect(lambda: self.removed.emit(self))
        
        layout.addWidget(self.file_input, 3)
        layout.addWidget(browse_btn)
        layout.addWidget(self.channel_combo)
        layout.addWidget(self.invert_check)
        layout.addWidget(remove_btn)
        
        self.setLayout(layout)
    
    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Texture", "",
            "Image Files (*.png *.jpg *.bmp *.tga *.tif);;All Files (*)"
        )
        if file_path:
            self.file_path = file_path
            self.file_input.setText(Path(file_path).name)
            self.changed.emit()
    
    def get_channel(self) -> str:
        return self.channel_combo.currentText()
    
    def is_inverted(self) -> bool:
        return self.invert_check.isChecked()
    
    def has_file(self) -> bool:
        return self.file_path is not None
    
    def get_file_path(self) -> Optional[str]:
        return self.file_path
