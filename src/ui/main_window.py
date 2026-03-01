"""
Main application window.
Single Responsibility: Coordinate UI components and handle user interactions.
"""

from pathlib import Path
from typing import Optional, List
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QMessageBox, 
    QFileDialog, QScrollArea, QTabWidget
)
from PySide6.QtGui import QFont

from src.ui.styles import Styles
from src.ui.widgets.texture_input_row import TextureInputRow
from src.ui.widgets.preview_panel import PreviewPanel
from src.ui.widgets.preset_panel import PresetPanel
from src.ui.widgets.trimsheet_panel import TrimSheetPanel
from src.core.processor import TextureProcessor
from src.core.presets import AVAILABLE_PRESETS
from src.core.trimsheet_processor import TrimSheetProcessor


class TexturePackerApp(QMainWindow):
    """Main application window for texture packing."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Texture Packer")
        self.setMinimumSize(950, 600)
        
        self.destination_path: Optional[str] = None
        self.texture_inputs: List[TextureInputRow] = []
        
        self._init_ui()
        self._apply_theme()
    
    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(0)

        # --- Tab widget -----------------------------------------------
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(Styles.tab_widget())

        self.tab_widget.addTab(self._create_packer_tab(), "Texture Packing")
        self.tab_widget.addTab(self._create_trimsheet_tab(), "TrimSheet Generation")

        root_layout.addWidget(self.tab_widget)
        central_widget.setLayout(root_layout)

    # ------------------------------------------------------------------
    # Tab builders
    # ------------------------------------------------------------------

    def _create_packer_tab(self) -> QWidget:
        """Build the original channel-packing UI inside a tab widget."""
        tab = QWidget()
        layout = QHBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        controls_panel = self._create_controls_panel()
        self.preview_panel = PreviewPanel()

        layout.addLayout(controls_panel, 60)
        layout.addWidget(self.preview_panel, 40)
        tab.setLayout(layout)
        return tab

    def _create_trimsheet_tab(self) -> QWidget:
        """Build the TrimSheet generation UI inside a tab widget."""
        tab = QWidget()
        layout = QHBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        self.trimsheet_panel = TrimSheetPanel()
        self.trimsheet_preview = PreviewPanel()

        # Wire signals
        self.trimsheet_panel.preview_requested.connect(
            self._update_trimsheet_preview
        )
        self.trimsheet_panel.generate_requested.connect(
            self._generate_trimsheets
        )

        layout.addWidget(self.trimsheet_panel, 60)
        layout.addWidget(self.trimsheet_preview, 40)
        tab.setLayout(layout)
        return tab
    
    def _create_controls_panel(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        layout.addWidget(self._create_header())
        layout.addSpacing(15)
        
        self.preset_panel = PresetPanel()
        self._setup_presets()
        layout.addWidget(self.preset_panel)
        layout.addSpacing(10)
        
        inputs_section = self._create_inputs_section()
        layout.addWidget(inputs_section['label'])
        layout.addWidget(inputs_section['scroll'], 1)
        layout.addWidget(inputs_section['add_button'])
        
        layout.addSpacing(10)
        layout.addLayout(self._create_destination_section())
        
        layout.addSpacing(20)
        layout.addWidget(self._create_process_button())
        
        layout.addSpacing(10)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {Styles.TEXT_MUTED}; font-size: 10px;")
        layout.addWidget(self.status_label)
        
        return layout
    
    def _create_header(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("Texture Packer")
        title.setFont(QFont("", 18, QFont.Bold))
        
        subtitle = QLabel("Flexible texture channel packing for any engine")
        subtitle.setFont(QFont("", 10))
        subtitle.setStyleSheet(f"color: {Styles.TEXT_MUTED};")
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        container.setLayout(layout)
        return container
    
    def _setup_presets(self):
        for preset_class in AVAILABLE_PRESETS:
            self.preset_panel.add_preset(
                preset_class.name,
                lambda _checked=False, p=preset_class: self._apply_preset(p)
            )
    
    def _create_inputs_section(self) -> dict:
        label = QLabel("Texture Inputs:")
        label.setFont(QFont("", 11, QFont.Bold))
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        self.inputs_layout = QVBoxLayout()
        self.inputs_layout.setSpacing(10)
        scroll_content.setLayout(self.inputs_layout)
        scroll.setWidget(scroll_content)
        
        add_btn = QPushButton("+ Add Input")
        add_btn.setMaximumWidth(150)
        add_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        add_btn.clicked.connect(self._add_texture_input)
        
        return {
            'label': label,
            'scroll': scroll,
            'add_button': add_btn
        }
    
    def _create_destination_section(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        label = QLabel("Output Destination:")
        
        file_layout = QHBoxLayout()
        file_layout.setSpacing(10)
        
        self.destination_input = QLineEdit()
        self.destination_input.setReadOnly(True)
        self.destination_input.setPlaceholderText("Select output file...")
        self.destination_input.setStyleSheet(Styles.input_field())
        
        browse_btn = QPushButton("Browse...")
        browse_btn.setMaximumWidth(100)
        browse_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        browse_btn.clicked.connect(self._browse_destination)
        
        file_layout.addWidget(self.destination_input)
        file_layout.addWidget(browse_btn)
        
        layout.addWidget(label)
        layout.addLayout(file_layout)
        return layout
    
    def _create_process_button(self) -> QPushButton:
        btn = QPushButton("Process & Save")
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
        btn.clicked.connect(self._process_textures)
        return btn
    
    # ------------------------------------------------------------------
    # TrimSheet handlers
    # ------------------------------------------------------------------

    def _update_trimsheet_preview(self):
        """Regenerate the live wireframe preview for the trimsheet tab."""
        materials = self.trimsheet_panel.collect_material_data()
        max_size = self.trimsheet_panel.get_max_size()

        preview = TrimSheetProcessor.generate_preview(materials, max_size)
        if preview:
            self.trimsheet_preview.update_preview(preview)
        else:
            self.trimsheet_preview.show_no_preview()

    def _generate_trimsheets(self, materials, map_names, max_size):
        """Run the full trimsheet generation and save to disk."""
        # Ask user for an output folder
        output_dir = QFileDialog.getExistingDirectory(
            self, "Select Output Folder"
        )
        if not output_dir:
            return

        try:
            atlases = TrimSheetProcessor.generate(materials, map_names, max_size)

            saved_files = []
            for map_name, image in atlases.items():
                safe_name = map_name.replace(" ", "_")
                file_path = Path(output_dir) / f"{safe_name}.png"
                image.save(str(file_path))
                saved_files.append(file_path.name)

            # Show the first atlas in preview
            first_map = map_names[0]
            self.trimsheet_preview.update_preview(atlases[first_map])

            self.trimsheet_panel.update_status(
                f"Success! Saved {len(saved_files)} atlas(es) to {output_dir}"
            )
            QMessageBox.information(
                self, "Success",
                f"TrimSheets generated successfully!\n\n"
                f"Files: {', '.join(saved_files)}\n"
                f"Size: {max_size}×{max_size}\n"
                f"Output: {output_dir}"
            )

        except ValueError as e:
            QMessageBox.critical(self, "Packing Error", str(e))
            self.trimsheet_panel.update_status(f"Error: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
            self.trimsheet_panel.update_status(f"Error: {str(e)}")

    # ------------------------------------------------------------------
    # Theme
    # ------------------------------------------------------------------

    def _apply_theme(self):
        self.setStyleSheet(Styles.main_window())
    
    def _add_texture_input(self, label: Optional[str] = None, channel: Optional[str] = None):
        input_row = TextureInputRow(label, channel)
        input_row.changed.connect(self._update_preview)
        input_row.removed.connect(self._remove_texture_input)
        
        self.inputs_layout.addWidget(input_row)
        self.texture_inputs.append(input_row)
    
    def _remove_texture_input(self, input_row: TextureInputRow):
        self.texture_inputs.remove(input_row)
        self.inputs_layout.removeWidget(input_row)
        input_row.deleteLater()
        self._update_preview()
    
    def _apply_preset(self, preset_class):
        if not hasattr(preset_class, 'get_inputs') or not callable(preset_class.get_inputs):
            self._update_status("Error: Invalid preset configuration")
            QMessageBox.warning(self, "Preset Error", "Selected preset is invalid.")
            return

        for inp in self.texture_inputs[:]:
            self.inputs_layout.removeWidget(inp)
            inp.deleteLater()
        self.texture_inputs.clear()
        
        for preset_input in preset_class.get_inputs():
            self._add_texture_input(preset_input.label, preset_input.channel)
        
        self._update_preview()
        self._update_status(f"{preset_class.name} preset applied")
    
    def _browse_destination(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Packed Texture", "",
            "PNG Files (*.png);;All Files (*)"
        )
        if file_path:
            if not file_path.endswith('.png'):
                file_path += '.png'
            self.destination_path = file_path
            self.destination_input.setText(Path(file_path).name)
            self._update_status(f"Destination: {Path(file_path).name}")
    
    def _update_preview(self):
        result = TextureProcessor.process_inputs(self.texture_inputs)
        
        if result:
            self.preview_panel.update_preview(result)
        else:
            self.preview_panel.show_no_preview()
    
    def _update_status(self, message: str):
        self.status_label.setText(message)
    
    def _process_textures(self):
        if not self.destination_path:
            QMessageBox.warning(self, "Missing Input", "Please select a destination for the output.")
            return
        
        valid_inputs = [inp for inp in self.texture_inputs if inp.has_file()]
        if not valid_inputs:
            QMessageBox.warning(self, "Missing Input", "Please select at least one texture.")
            return
        
        try:
            result = TextureProcessor.process_inputs(self.texture_inputs)
            if not result:
                raise ValueError("Failed to process textures")
            
            result.save(self.destination_path)
            
            self._update_status(f"Success! Saved to {Path(self.destination_path).name}")
            QMessageBox.information(
                self, "Success",
                f"Textures packed successfully!\n\n"
                f"Output: {self.destination_path}\n"
                f"Size: {result.width}x{result.height}"
            )
        
        except FileNotFoundError as e:
            QMessageBox.critical(self, "File Error", f"Could not open file: {str(e)}")
            self._update_status("Error: File not found")
        except ValueError as e:
            QMessageBox.critical(self, "Format Error", f"Invalid image format: {str(e)}")
            self._update_status("Error: Invalid image format")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
            self._update_status(f"Error: {str(e)}")
