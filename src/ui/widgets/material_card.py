"""
Material card widget for the TrimSheet tab.
Single Responsibility: Manages a single material with name, tile size,
and dynamic texture-map file inputs.
"""

from pathlib import Path
from typing import Optional, Dict, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QComboBox, QLabel, QFileDialog, QFrame,
)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont

from src.ui.styles import Styles


class _MapFileRow(QWidget):
    """A single row: map-name label + file input + browse button."""

    changed = Signal()

    def __init__(self, map_name: str, parent=None):
        super().__init__(parent)
        self.map_name = map_name
        self.file_path: Optional[str] = None
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout()
        layout.setSpacing(6)
        layout.setContentsMargins(0, 0, 0, 0)

        label = QLabel(self.map_name + ":")
        label.setMinimumWidth(100)
        label.setStyleSheet(f"color: {Styles.TEXT_SECONDARY}; font-size: 11px;")
        layout.addWidget(label)

        self.file_input = QLineEdit()
        self.file_input.setReadOnly(True)
        self.file_input.setPlaceholderText("(empty)")
        self.file_input.setStyleSheet(Styles.input_field())
        layout.addWidget(self.file_input, 1)

        browse_btn = QPushButton("Browse")
        browse_btn.setMaximumWidth(70)
        browse_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        browse_btn.clicked.connect(self._browse_file)
        layout.addWidget(browse_btn)

        self.setLayout(layout)

    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Select {self.map_name} texture", "",
            "Image Files (*.png *.jpg *.bmp *.tga *.tif);;All Files (*)",
        )
        if file_path:
            self.file_path = file_path
            self.file_input.setText(Path(file_path).name)
            self.changed.emit()

    def get_file_path(self) -> Optional[str]:
        return self.file_path


class MaterialCard(QWidget):
    """
    A card representing a single material in the TrimSheet tab.

    Displays a material name, a tile-size selector, and one file-input
    row per defined texture map.  The map rows are kept in sync with the
    parent panel via ``update_map_slots()``.
    """

    changed = Signal()                # any edit inside the card
    removed = Signal(object)          # "remove me" request (passes self)

    SCALE_OPTIONS = [
        ("0.125×", 0.125),
        ("0.25×",  0.25),
        ("0.5×",   0.5),
        ("1×",     1.0),
        ("2×",     2.0),
    ]
    DEFAULT_SCALE_INDEX = 3  # 1×

    def __init__(self, default_name: str = "Material", map_names: List[str] = None, parent=None):
        super().__init__(parent)
        self._map_rows: Dict[str, _MapFileRow] = {}
        self._init_ui(default_name, map_names or [])

    # ------------------------------------------------------------------
    # UI setup
    # ------------------------------------------------------------------

    def _init_ui(self, default_name: str, map_names: List[str]):
        self.setStyleSheet(f"""
            MaterialCard {{
                background-color: {Styles.MEDIUM_BG};
                border: 1px solid {Styles.BORDER};
                border-radius: 6px;
            }}
        """)

        outer = QVBoxLayout()
        outer.setSpacing(8)
        outer.setContentsMargins(12, 10, 12, 10)

        # --- Header row: name + scale + remove ------------------------
        header = QHBoxLayout()
        header.setSpacing(8)

        self.name_input = QLineEdit(default_name)
        self.name_input.setPlaceholderText("Material name")
        self.name_input.setStyleSheet(Styles.input_field())
        self.name_input.textChanged.connect(lambda _: self.changed.emit())
        header.addWidget(self.name_input, 1)

        scale_label = QLabel("Scale:")
        scale_label.setStyleSheet(f"color: {Styles.TEXT_SECONDARY};")
        header.addWidget(scale_label)

        self.scale_combo = QComboBox()
        for label, _val in self.SCALE_OPTIONS:
            self.scale_combo.addItem(label)
        self.scale_combo.setCurrentIndex(self.DEFAULT_SCALE_INDEX)
        self.scale_combo.setMaximumWidth(90)
        self.scale_combo.setStyleSheet(Styles.combobox())
        self.scale_combo.currentIndexChanged.connect(lambda _: self.changed.emit())
        header.addWidget(self.scale_combo)

        remove_btn = QPushButton("×")
        remove_btn.setMaximumWidth(30)
        remove_btn.setFont(QFont("", 14, QFont.Bold))
        remove_btn.setStyleSheet(Styles.button(Styles.ACCENT_RED, Styles.ACCENT_RED_HOVER))
        remove_btn.clicked.connect(lambda: self.removed.emit(self))
        header.addWidget(remove_btn)

        outer.addLayout(header)

        # --- Separator line -------------------------------------------
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color: {Styles.BORDER};")
        outer.addWidget(sep)

        # --- Map file rows (dynamic) ----------------------------------
        self.maps_layout = QVBoxLayout()
        self.maps_layout.setSpacing(4)
        outer.addLayout(self.maps_layout)

        self.setLayout(outer)

        # Populate initial map rows
        for name in map_names:
            self._add_map_row(name)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update_map_slots(self, map_names: List[str]):
        """
        Synchronise the file-input rows with the current list of
        texture-map names.  Preserves file selections for maps that
        still exist.
        """
        current_names = set(self._map_rows.keys())
        desired_names = set(map_names)

        # Remove rows for maps that no longer exist
        for name in current_names - desired_names:
            row = self._map_rows.pop(name)
            self.maps_layout.removeWidget(row)
            row.deleteLater()

        # Add rows for new maps (in order)
        for name in map_names:
            if name not in self._map_rows:
                self._add_map_row(name)

        # Reorder rows to match map_names order
        for i, name in enumerate(map_names):
            row = self._map_rows[name]
            self.maps_layout.removeWidget(row)
            self.maps_layout.insertWidget(i, row)

    def get_name(self) -> str:
        return self.name_input.text().strip() or "Unnamed"

    def get_scale(self) -> float:
        idx = self.scale_combo.currentIndex()
        return self.SCALE_OPTIONS[idx][1]

    def get_textures(self) -> Dict[str, Optional[str]]:
        """Return {map_name: file_path_or_None} for every map slot."""
        return {name: row.get_file_path() for name, row in self._map_rows.items()}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _add_map_row(self, map_name: str):
        row = _MapFileRow(map_name)
        row.changed.connect(self.changed.emit)
        self.maps_layout.addWidget(row)
        self._map_rows[map_name] = row
