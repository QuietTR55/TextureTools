"""
TrimSheet panel widget – left-side controller for the TrimSheet tab.
Single Responsibility: Manages texture-map definitions, materials list,
export settings, and emits signals for preview / generation.
"""

from typing import List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QScrollArea, QMessageBox, QFileDialog,
)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont

from src.ui.styles import Styles
from src.ui.widgets.material_card import MaterialCard
from src.core.trimsheet_processor import MaterialData


class TrimSheetPanel(QWidget):
    """
    Left-side panel for the TrimSheet Generation tab.

    Sections
    --------
    1. Texture Maps – user-defined map names (add / remove).
    2. Materials    – scrollable list of ``MaterialCard`` widgets.
    3. Export size  – max atlas dimension combo.
    4. Generate     – triggers atlas generation.

    Signals
    -------
    preview_requested()
        Emitted whenever the layout may have changed so the parent can
        refresh the live preview.
    generate_requested(list[MaterialData], list[str], int)
        Emitted when the user presses *Generate*.  Carries the material
        data list, the map-name list, and the max export size.
    """

    preview_requested = Signal()
    generate_requested = Signal(list, list, int)

    EXPORT_SIZES = ["512", "1024", "2048", "4096", "8192"]
    DEFAULT_EXPORT_SIZE = "4096"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._map_names: List[str] = []
        self._material_cards: List[MaterialCard] = []
        self._material_counter = 0
        self._init_ui()

    # ==================================================================
    # UI construction
    # ==================================================================

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self._create_header())
        layout.addSpacing(10)
        layout.addWidget(self._create_maps_section())
        layout.addSpacing(10)
        layout.addWidget(self._create_materials_header())
        layout.addWidget(self._create_materials_scroll(), 1)
        layout.addWidget(self._create_add_material_btn())
        layout.addSpacing(10)
        layout.addLayout(self._create_export_section())
        layout.addSpacing(15)
        layout.addWidget(self._create_generate_button())

        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {Styles.TEXT_MUTED}; font-size: 10px;")
        layout.addSpacing(6)
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    # --- header --------------------------------------------------------

    def _create_header(self) -> QWidget:
        container = QWidget()
        vbox = QVBoxLayout()
        vbox.setSpacing(5)
        vbox.setContentsMargins(0, 0, 0, 0)

        title = QLabel("TrimSheet Generator")
        title.setFont(QFont("", 18, QFont.Bold))

        subtitle = QLabel("Arrange materials into atlas trimsheets")
        subtitle.setFont(QFont("", 10))
        subtitle.setStyleSheet(f"color: {Styles.TEXT_MUTED};")

        vbox.addWidget(title)
        vbox.addWidget(subtitle)
        container.setLayout(vbox)
        return container

    # --- texture maps section ------------------------------------------

    def _create_maps_section(self) -> QWidget:
        container = QWidget()
        vbox = QVBoxLayout()
        vbox.setSpacing(6)
        vbox.setContentsMargins(0, 0, 0, 0)

        header = QHBoxLayout()
        label = QLabel("Texture Maps:")
        label.setFont(QFont("", 11, QFont.Bold))
        header.addWidget(label)
        header.addStretch()

        add_map_btn = QPushButton("+ Add Map")
        add_map_btn.setMaximumWidth(110)
        add_map_btn.setStyleSheet(Styles.button(Styles.ACCENT_BLUE, Styles.ACCENT_BLUE_HOVER, Styles.ACCENT_BLUE_PRESSED))
        add_map_btn.clicked.connect(self._add_map)
        header.addWidget(add_map_btn)

        vbox.addLayout(header)

        self.maps_layout = QVBoxLayout()
        self.maps_layout.setSpacing(4)
        vbox.addLayout(self.maps_layout)

        container.setLayout(vbox)
        return container

    # --- materials section ---------------------------------------------

    def _create_materials_header(self) -> QLabel:
        label = QLabel("Materials:")
        label.setFont(QFont("", 11, QFont.Bold))
        return label

    def _create_materials_scroll(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

        scroll_content = QWidget()
        self.materials_layout = QVBoxLayout()
        self.materials_layout.setSpacing(10)
        self.materials_layout.addStretch()
        scroll_content.setLayout(self.materials_layout)
        scroll.setWidget(scroll_content)
        return scroll

    def _create_add_material_btn(self) -> QPushButton:
        btn = QPushButton("+ Add Material")
        btn.setMaximumWidth(160)
        btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        btn.clicked.connect(self._add_material)
        return btn

    # --- export settings -----------------------------------------------

    def _create_export_section(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)

        label = QLabel("Max Export Size:")
        label.setFont(QFont("", 11, QFont.Bold))
        row.addWidget(label)

        self.export_size_combo = QComboBox()
        self.export_size_combo.addItems(self.EXPORT_SIZES)
        self.export_size_combo.setCurrentText(self.DEFAULT_EXPORT_SIZE)
        self.export_size_combo.setMaximumWidth(100)
        self.export_size_combo.setStyleSheet(Styles.combobox())
        self.export_size_combo.currentIndexChanged.connect(
            lambda: self.preview_requested.emit()
        )
        row.addWidget(self.export_size_combo)
        row.addStretch()

        return row

    # --- generate button -----------------------------------------------

    def _create_generate_button(self) -> QPushButton:
        btn = QPushButton("Generate TrimSheets")
        btn.setMinimumHeight(45)
        btn.setFont(QFont("", 11, QFont.Bold))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Styles.ACCENT_GREEN};
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                padding: 10px;
            }}
            QPushButton:hover {{
                background-color: {Styles.ACCENT_GREEN_HOVER};
            }}
            QPushButton:pressed {{
                background-color: {Styles.ACCENT_GREEN_PRESSED};
            }}
        """)
        btn.clicked.connect(self._on_generate)
        return btn

    # ==================================================================
    # Slots / actions
    # ==================================================================

    # --- map management ------------------------------------------------

    def _add_map(self):
        """Add a new texture-map name row."""
        row_widget = QWidget()
        row_layout = QHBoxLayout()
        row_layout.setSpacing(6)
        row_layout.setContentsMargins(0, 0, 0, 0)

        line_edit = QLineEdit()
        line_edit.setPlaceholderText("Map name (e.g. Base, Normals…)")
        line_edit.setStyleSheet(Styles.input_field())
        line_edit.textChanged.connect(self._sync_map_names)
        row_layout.addWidget(line_edit, 1)

        remove_btn = QPushButton("×")
        remove_btn.setMaximumWidth(30)
        remove_btn.setFont(QFont("", 14, QFont.Bold))
        remove_btn.setStyleSheet(Styles.button(Styles.ACCENT_RED, Styles.ACCENT_RED_HOVER))
        remove_btn.clicked.connect(lambda _=False, w=row_widget: self._remove_map(w))
        row_layout.addWidget(remove_btn)

        row_widget.setLayout(row_layout)
        self.maps_layout.addWidget(row_widget)

        self._sync_map_names()

    def _remove_map(self, row_widget: QWidget):
        self.maps_layout.removeWidget(row_widget)
        row_widget.deleteLater()
        # Defer sync so the widget is actually gone
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self._sync_map_names)

    def _sync_map_names(self):
        """
        Re-read map names from all map rows, update every MaterialCard,
        and request a preview refresh.
        """
        names: List[str] = []
        for i in range(self.maps_layout.count()):
            widget = self.maps_layout.itemAt(i).widget()
            if widget is None:
                continue
            le = widget.findChild(QLineEdit)
            if le:
                text = le.text().strip()
                if text:
                    names.append(text)

        self._map_names = names

        for card in self._material_cards:
            card.update_map_slots(names)

        self.preview_requested.emit()

    # --- material management -------------------------------------------

    def _add_material(self):
        self._material_counter += 1
        card = MaterialCard(
            default_name=f"Material {self._material_counter}",
            map_names=list(self._map_names),
        )
        card.changed.connect(lambda: self.preview_requested.emit())
        card.removed.connect(self._remove_material)

        # Insert before the trailing stretch
        idx = self.materials_layout.count() - 1
        self.materials_layout.insertWidget(idx, card)
        self._material_cards.append(card)
        self.preview_requested.emit()

    def _remove_material(self, card: MaterialCard):
        self._material_cards.remove(card)
        self.materials_layout.removeWidget(card)
        card.deleteLater()
        self.preview_requested.emit()

    # --- generation ----------------------------------------------------

    def _on_generate(self):
        """Validate inputs, then emit ``generate_requested``."""
        if not self._map_names:
            QMessageBox.warning(
                self, "Missing Maps",
                "Please define at least one texture map name.",
            )
            return

        if not self._material_cards:
            QMessageBox.warning(
                self, "Missing Materials",
                "Please add at least one material.",
            )
            return

        # Check for duplicate material names
        names = [c.get_name() for c in self._material_cards]
        if len(names) != len(set(names)):
            QMessageBox.warning(
                self, "Duplicate Names",
                "Each material must have a unique name.\n"
                "Please rename duplicates before generating.",
            )
            return

        materials = self._collect_material_data()
        max_size = int(self.export_size_combo.currentText())
        self.generate_requested.emit(materials, list(self._map_names), max_size)

    # ==================================================================
    # Public helpers
    # ==================================================================

    def collect_material_data(self) -> List[MaterialData]:
        return self._collect_material_data()

    def get_max_size(self) -> int:
        return int(self.export_size_combo.currentText())

    def get_map_names(self) -> List[str]:
        return list(self._map_names)

    def update_status(self, message: str):
        self.status_label.setText(message)

    # ==================================================================
    # Internal helpers
    # ==================================================================

    def _collect_material_data(self) -> List[MaterialData]:
        materials: List[MaterialData] = []
        for card in self._material_cards:
            materials.append(
                MaterialData(
                    name=card.get_name(),
                    scale=card.get_scale(),
                    textures=card.get_textures(),
                )
            )
        return materials
