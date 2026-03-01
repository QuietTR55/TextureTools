#!/usr/bin/env python3
"""
Texture Packer - A PySide6 desktop utility for combining grayscale textures into RGBA format.
Refactored for better code organization and maintainability.
"""

import sys
from pathlib import Path
from typing import Optional, List, Tuple
from PIL import Image
import numpy as np
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QMessageBox, QFileDialog, 
    QCheckBox, QComboBox, QScrollArea
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap, QImage


class Styles:
    """Centralized stylesheet definitions."""
    
    DARK_BG = "#1e1e1e"
    MEDIUM_BG = "#2b2b2b"
    BORDER = "#444444"
    BORDER_HOVER = "#555555"
    ACCENT_GREEN = "#2d8f5c"
    ACCENT_GREEN_HOVER = "#3a9f6f"
    ACCENT_GREEN_PRESSED = "#246b47"
    ACCENT_BLUE = "#3a4a8c"
    ACCENT_BLUE_HOVER = "#4a5a9c"
    ACCENT_BLUE_PRESSED = "#2a3a7c"
    ACCENT_RED = "#8b3333"
    ACCENT_RED_HOVER = "#a33939"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#aaaaaa"
    TEXT_MUTED = "#888888"

    @staticmethod
    def input_field() -> str:
        return f"""
            QLineEdit {{
                background-color: {Styles.MEDIUM_BG};
                border: 1px solid {Styles.BORDER};
                border-radius: 4px;
                padding: 8px;
                color: {Styles.TEXT_PRIMARY};
            }}
        """

    @staticmethod
    def button(bg_color: str, hover_color: str, pressed_color: Optional[str] = None) -> str:
        pressed = pressed_color or bg_color
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: 1px solid {Styles.BORDER_HOVER};
                border-radius: 4px;
                padding: 8px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {pressed};
            }}
        """

    @staticmethod
    def combobox() -> str:
        return f"""
            QComboBox {{
                background-color: {Styles.MEDIUM_BG};
                border: 1px solid {Styles.BORDER};
                border-radius: 4px;
                padding: 6px;
                color: {Styles.TEXT_PRIMARY};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {Styles.MEDIUM_BG};
                border: 1px solid {Styles.BORDER};
                selection-background-color: {Styles.ACCENT_GREEN};
                color: {Styles.TEXT_PRIMARY};
            }}
        """

    @staticmethod
    def checkbox() -> str:
        return f"""
            QCheckBox {{
                color: {Styles.TEXT_SECONDARY};
                spacing: 5px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                background-color: {Styles.MEDIUM_BG};
                border: 1px solid {Styles.BORDER};
                border-radius: 3px;
            }}
            QCheckBox::indicator:checked {{
                background-color: {Styles.ACCENT_GREEN};
                border: 1px solid {Styles.ACCENT_GREEN};
            }}
            QCheckBox::indicator:hover {{
                border: 1px solid {Styles.BORDER_HOVER};
            }}
        """


class TextureInputRow(QWidget):
    """A single row for texture input with file selector, channel selector, and options."""
    
    # Signal emitted when the input changes
    changed = Signal()
    removed = Signal(object)  # Emits self when removed
    
    CHANNELS = ["Red", "Green", "Blue", "Alpha"]
    
    def __init__(self, label: Optional[str] = None, channel: Optional[str] = None, parent=None):
        super().__init__(parent)
        self.file_path: Optional[str] = None
        self._init_ui(label, channel)
    
    def _init_ui(self, label: Optional[str], channel: Optional[str]):
        """Initialize the UI components."""
        layout = QHBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Optional label for preset inputs
        if label:
            label_widget = QLabel(label + ":")
            label_widget.setMinimumWidth(100)
            label_widget.setStyleSheet(f"color: {Styles.TEXT_PRIMARY}; font-weight: bold;")
            layout.addWidget(label_widget)
        
        # File path display
        self.file_input = QLineEdit()
        self.file_input.setReadOnly(True)
        self.file_input.setPlaceholderText("No file selected")
        self.file_input.setStyleSheet(Styles.input_field())
        
        # Browse button
        browse_btn = QPushButton("Browse")
        browse_btn.setMaximumWidth(80)
        browse_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        browse_btn.clicked.connect(self._browse_file)
        
        # Channel selector
        self.channel_combo = QComboBox()
        self.channel_combo.addItems(self.CHANNELS)
        if channel and channel in self.CHANNELS:
            self.channel_combo.setCurrentText(channel)
        self.channel_combo.setMaximumWidth(100)
        self.channel_combo.setStyleSheet(Styles.combobox())
        self.channel_combo.currentIndexChanged.connect(self.changed.emit)
        
        # Invert checkbox
        self.invert_check = QCheckBox("Invert")
        self.invert_check.setStyleSheet(Styles.checkbox())
        self.invert_check.stateChanged.connect(self.changed.emit)
        
        # Remove button
        remove_btn = QPushButton("×")
        remove_btn.setMaximumWidth(30)
        remove_btn.setStyleSheet(Styles.button(Styles.ACCENT_RED, Styles.ACCENT_RED_HOVER))
        remove_btn.setFont(QFont("", 16, QFont.Bold))
        remove_btn.clicked.connect(lambda: self.removed.emit(self))
        
        # Add to layout
        layout.addWidget(self.file_input, 3)
        layout.addWidget(browse_btn)
        layout.addWidget(self.channel_combo)
        layout.addWidget(self.invert_check)
        layout.addWidget(remove_btn)
        
        self.setLayout(layout)
    
    def _browse_file(self):
        """Open file dialog to select a texture."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Texture", "",
            "Image Files (*.png *.jpg *.bmp *.tga *.tif);;All Files (*)"
        )
        if file_path:
            self.file_path = file_path
            self.file_input.setText(Path(file_path).name)
            self.changed.emit()
    
    def get_channel(self) -> str:
        """Get the currently selected channel."""
        return self.channel_combo.currentText()
    
    def is_inverted(self) -> bool:
        """Check if inversion is enabled."""
        return self.invert_check.isChecked()
    
    def has_file(self) -> bool:
        """Check if a file is selected."""
        return self.file_path is not None


class PreviewPanel(QWidget):
    """Preview panel for displaying the combined texture."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the preview UI."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        title = QLabel("Preview")
        title.setFont(QFont("", 12, QFont.Bold))
        layout.addWidget(title)
        
        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(350, 350)
        self.preview_label.setMaximumSize(500, 500)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet(f"""
            QLabel {{
                background-color: {Styles.MEDIUM_BG};
                border: 2px solid {Styles.BORDER};
                border-radius: 8px;
            }}
        """)
        self.show_no_preview()
        
        layout.addWidget(self.preview_label)
        layout.addStretch()
        self.setLayout(layout)
    
    def show_no_preview(self):
        """Display no preview message."""
        self.preview_label.setText("No preview\n\nSelect textures to see preview")
        self.preview_label.setPixmap(QPixmap())
    
    def update_preview(self, rgba_image: Image.Image):
        """Update the preview with a new image."""
        try:
            # Convert PIL image to QPixmap
            result_bytes = rgba_image.tobytes("raw", "RGBA")
            qimage = QImage(result_bytes, rgba_image.width, rgba_image.height, QImage.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qimage)
            
            # Scale to fit preview area
            scaled_pixmap = pixmap.scaled(
                self.preview_label.width() - 20,
                self.preview_label.height() - 20,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            
            self.preview_label.setPixmap(scaled_pixmap)
        except Exception as e:
            self.preview_label.setText(f"Preview error:\n{str(e)}")
            self.preview_label.setPixmap(QPixmap())


class TextureProcessor:
    """Handles the actual texture processing logic."""
    
    @staticmethod
    def process_inputs(inputs: List[TextureInputRow]) -> Optional[Image.Image]:
        """
        Process texture inputs and return a combined RGBA image.
        
        Args:
            inputs: List of TextureInputRow widgets with file paths
            
        Returns:
            PIL Image in RGBA format, or None if no valid inputs
        """
        valid_inputs = [inp for inp in inputs if inp.has_file()]
        if not valid_inputs:
            return None
        
        # Load images and determine target size
        images = []
        for inp in valid_inputs:
            img = Image.open(inp.file_path).convert('L')
            images.append(img)
        
        max_width = max(img.width for img in images)
        max_height = max(img.height for img in images)
        array_shape = (max_height, max_width)
        
        # Initialize RGBA channels
        channels = {
            'Red': np.zeros(array_shape, dtype=np.uint8),
            'Green': np.zeros(array_shape, dtype=np.uint8),
            'Blue': np.zeros(array_shape, dtype=np.uint8),
            'Alpha': np.full(array_shape, 255, dtype=np.uint8)  # Default opaque
        }
        
        # Process each input
        for inp in valid_inputs:
            img = Image.open(inp.file_path).convert('L')
            img = img.resize((max_width, max_height), Image.Resampling.LANCZOS)
            array = np.array(img, dtype=np.float32)
            
            # Apply inversion if needed
            if inp.is_inverted():
                array = 255 - array
            
            array = array.astype(np.uint8)
            channels[inp.get_channel()] = array
        
        # Stack channels into RGBA
        rgba_array = np.stack([
            channels['Red'],
            channels['Green'],
            channels['Blue'],
            channels['Alpha']
        ], axis=2).astype(np.uint8)
        
        return Image.fromarray(rgba_array, 'RGBA')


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
        """Initialize the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        root_layout = QHBoxLayout()
        root_layout.setSpacing(20)
        root_layout.setContentsMargins(20, 20, 20, 20)
        
        # Left panel - controls
        controls_panel = self._create_controls_panel()
        
        # Right panel - preview
        self.preview_panel = PreviewPanel()
        
        root_layout.addLayout(controls_panel, 60)
        root_layout.addWidget(self.preview_panel, 40)
        
        central_widget.setLayout(root_layout)
    
    def _create_controls_panel(self) -> QVBoxLayout:
        """Create the left control panel."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Header
        layout.addWidget(self._create_header())
        layout.addSpacing(15)
        
        # Presets
        layout.addWidget(self._create_presets_section())
        layout.addSpacing(10)
        
        # Texture inputs
        inputs_section = self._create_inputs_section()
        layout.addWidget(inputs_section['label'])
        layout.addWidget(inputs_section['scroll'], 1)
        layout.addWidget(inputs_section['add_button'])
        
        # Destination
        layout.addSpacing(10)
        layout.addLayout(self._create_destination_section())
        
        # Process button
        layout.addSpacing(20)
        layout.addWidget(self._create_process_button())
        
        # Status
        layout.addSpacing(10)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {Styles.TEXT_MUTED}; font-size: 10px;")
        layout.addWidget(self.status_label)
        
        return layout
    
    def _create_header(self) -> QWidget:
        """Create the header section."""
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
    
    def _create_presets_section(self) -> QWidget:
        """Create the presets section."""
        container = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label = QLabel("Quick Presets:")
        label.setFont(QFont("", 11, QFont.Bold))
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        unity_btn = QPushButton("Unity HDRP/URP")
        unity_btn.setStyleSheet(Styles.button(
            Styles.ACCENT_BLUE, 
            Styles.ACCENT_BLUE_HOVER, 
            Styles.ACCENT_BLUE_PRESSED
        ))
        unity_btn.clicked.connect(self._apply_unity_preset)
        
        buttons_layout.addWidget(unity_btn)
        buttons_layout.addStretch()
        
        layout.addWidget(label)
        layout.addLayout(buttons_layout)
        container.setLayout(layout)
        return container
    
    def _create_inputs_section(self) -> dict:
        """Create the texture inputs section."""
        label = QLabel("Texture Inputs:")
        label.setFont(QFont("", 11, QFont.Bold))
        
        # Scrollable area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        self.inputs_layout = QVBoxLayout()
        self.inputs_layout.setSpacing(10)
        scroll_content.setLayout(self.inputs_layout)
        scroll.setWidget(scroll_content)
        
        # Add button
        add_btn = QPushButton("+ Add Input")
        add_btn.setMaximumWidth(150)
        add_btn.setStyleSheet(Styles.button(Styles.BORDER, Styles.BORDER_HOVER))
        add_btn.clicked.connect(self._add_texture_input)
        
        return {
            'label': label,
            'scroll': scroll,
            'add_button': add_btn
        }
    
    def _create_destination_section(self) -> QHBoxLayout:
        """Create the destination file selector."""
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
        """Create the main process button."""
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
    
    def _apply_theme(self):
        """Apply the dark theme to the application."""
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {Styles.DARK_BG};
            }}
            QWidget {{
                background-color: {Styles.DARK_BG};
                color: {Styles.TEXT_PRIMARY};
            }}
            QLabel {{
                color: {Styles.TEXT_PRIMARY};
            }}
        """)
    
    # === Event Handlers ===
    
    def _add_texture_input(self, label: Optional[str] = None, channel: Optional[str] = None):
        """Add a new texture input row."""
        input_row = TextureInputRow(label, channel)
        input_row.changed.connect(self._update_preview)
        input_row.removed.connect(self._remove_texture_input)
        
        self.inputs_layout.addWidget(input_row)
        self.texture_inputs.append(input_row)
    
    def _remove_texture_input(self, input_row: TextureInputRow):
        """Remove a texture input row."""
        self.texture_inputs.remove(input_row)
        self.inputs_layout.removeWidget(input_row)
        input_row.deleteLater()
        self._update_preview()
    
    def _apply_unity_preset(self):
        """Apply Unity preset configuration."""
        # Clear existing inputs
        for inp in self.texture_inputs[:]:
            self.inputs_layout.removeWidget(inp)
            inp.deleteLater()
        self.texture_inputs.clear()
        
        # Add Unity-specific inputs
        presets = [
            ("Metallic", "Red"),
            ("Occlusion (AO)", "Green"),
            ("Detail Mask", "Blue"),
            ("Smoothness", "Alpha")
        ]
        
        for label, channel in presets:
            self._add_texture_input(label, channel)
        
        self._update_preview()
        self._update_status("Unity preset applied")
    
    def _browse_destination(self):
        """Open file dialog for destination selection."""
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
        """Update the preview panel with current inputs."""
        result = TextureProcessor.process_inputs(self.texture_inputs)
        
        if result:
            self.preview_panel.update_preview(result)
        else:
            self.preview_panel.show_no_preview()
    
    def _update_status(self, message: str):
        """Update the status label."""
        self.status_label.setText(message)
    
    def _process_textures(self):
        """Process and save the combined texture."""
        # Validate inputs
        if not self.destination_path:
            QMessageBox.warning(self, "Missing Input", "Please select a destination for the output.")
            return
        
        valid_inputs = [inp for inp in self.texture_inputs if inp.has_file()]
        if not valid_inputs:
            QMessageBox.warning(self, "Missing Input", "Please select at least one texture.")
            return
        
        try:
            # Process textures
            result = TextureProcessor.process_inputs(self.texture_inputs)
            if not result:
                raise ValueError("Failed to process textures")
            
            # Save result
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


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    window = TexturePackerApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
