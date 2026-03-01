#!/usr/bin/env python3
"""
Texture Packer - A PySide6 desktop utility for combining grayscale textures into RGBA format.
Combines Metallic, Occlusion, and Smoothness textures into a single PNG with custom channel mapping.
"""

import sys
from pathlib import Path
from PIL import Image
import numpy as np
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QMessageBox, QFileDialog, QCheckBox, QComboBox, QScrollArea
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor, QPixmap, QImage


class TexturePackerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Texture Packer")
        self.setMinimumSize(950, 600)
        self.destination_path = None
        self.texture_inputs = []  # List of texture input widgets
        
        self.init_ui()
        self.apply_dark_theme()
    
    def init_ui(self):
        """Initialize the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main horizontal layout: controls on left, preview on right
        root_layout = QHBoxLayout()
        root_layout.setSpacing(20)
        root_layout.setContentsMargins(20, 20, 20, 20)
        
        # Left panel for controls
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        
        # Title
        title = QLabel("Texture Packer")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Flexible texture channel packing for any engine")
        subtitle_font = QFont()
        subtitle_font.setPointSize(10)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet("color: #888888;")
        main_layout.addWidget(subtitle)
        
        main_layout.addSpacing(15)
        
        # Presets section
        presets_label = QLabel("Quick Presets:")
        presets_label.setFont(QFont("", 11, QFont.Bold))
        main_layout.addWidget(presets_label)
        
        presets_layout = QHBoxLayout()
        presets_layout.setSpacing(10)
        
        unity_preset_btn = QPushButton("Unity HDRP/URP")
        unity_preset_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a4a8c;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4a5a9c;
            }
            QPushButton:pressed {
                background-color: #2a3a7c;
            }
        """)
        unity_preset_btn.clicked.connect(self.apply_unity_preset)
        
        presets_layout.addWidget(unity_preset_btn)
        presets_layout.addStretch()
        
        main_layout.addLayout(presets_layout)
        
        main_layout.addSpacing(10)
        
        # Texture inputs section with scroll area
        inputs_label = QLabel("Texture Inputs:")
        inputs_label.setFont(QFont("", 11, QFont.Bold))
        main_layout.addWidget(inputs_label)
        
        # Scrollable area for inputs
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        scroll_content = QWidget()
        self.inputs_layout = QVBoxLayout()
        self.inputs_layout.setSpacing(10)
        scroll_content.setLayout(self.inputs_layout)
        scroll.setWidget(scroll_content)
        
        main_layout.addWidget(scroll, 1)
        
        # Add button
        add_btn = QPushButton("+ Add Input")
        add_btn.setMaximumWidth(150)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #444444;
                color: white;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        add_btn.clicked.connect(self.add_texture_input)
        main_layout.addWidget(add_btn)
        
        # Don't add initial input - let user choose preset or add manually
        
        # Destination selection
        main_layout.addSpacing(10)
        main_layout.addWidget(QLabel("Output Destination:"))
        
        destination_layout = QHBoxLayout()
        destination_layout.setSpacing(10)
        
        self.destination_input = QLineEdit()
        self.destination_input.setReadOnly(True)
        self.destination_input.setPlaceholderText("Select output file...")
        self.destination_input.setStyleSheet("""
            QLineEdit {
                background-color: #2b2b2b;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 8px;
                color: #ffffff;
            }
        """)
        
        destination_btn = QPushButton("Browse...")
        destination_btn.setMaximumWidth(100)
        destination_btn.setStyleSheet("""
            QPushButton {
                background-color: #444444;
                color: white;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        destination_btn.clicked.connect(self.on_destination_browse)
        
        destination_layout.addWidget(self.destination_input)
        destination_layout.addWidget(destination_btn)
        main_layout.addLayout(destination_layout)
        
        # Process button
        main_layout.addSpacing(20)
        process_btn = QPushButton("Process & Save")
        process_btn.setMinimumHeight(45)
        process_btn.setFont(QFont("", 11, QFont.Bold))
        process_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d8f5c;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #3a9f6f;
            }
            QPushButton:pressed {
                background-color: #246b47;
            }
        """)
        process_btn.clicked.connect(self.process_textures)
        main_layout.addWidget(process_btn)
        
        # Status label
        main_layout.addSpacing(10)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #888888; font-size: 10px;")
        main_layout.addWidget(self.status_label)
        
        main_layout.addStretch()
        
        # Right panel for preview
        preview_layout = QVBoxLayout()
        preview_layout.setSpacing(10)
        
        preview_title = QLabel("Preview")
        preview_title.setFont(QFont("", 12, QFont.Bold))
        preview_layout.addWidget(preview_title)
        
        # Preview image display
        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(350, 350)
        self.preview_label.setMaximumSize(500, 500)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                background-color: #2b2b2b;
                border: 2px solid #444444;
                border-radius: 8px;
            }
        """)
        self.preview_label.setText("No preview\n\nSelect textures to see preview")
        preview_layout.addWidget(self.preview_label)
        preview_layout.addStretch()
        
        # Combine layouts
        root_layout.addLayout(main_layout, 60)
        root_layout.addLayout(preview_layout, 40)
        
        central_widget.setLayout(root_layout)
    
    
    def apply_unity_preset(self):
        """Apply Unity preset: Metallic(R), Occlusion(G), Detail Mask(B), Smoothness(A)."""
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
            self.add_texture_input(label=label, channel=channel)
        
        self.update_preview()
        self.update_status("Unity preset applied")
    
    def add_texture_input(self, label=None, channel=None):
        """Add a new texture input row."""
        input_widget = QWidget()
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)
        input_layout.setContentsMargins(0, 0, 0, 0)
        
        # Optional label for preset inputs
        if label:
            label_widget = QLabel(label + ":")
            label_widget.setMinimumWidth(100)
            label_widget.setStyleSheet("color: #ffffff; font-weight: bold;")
            input_layout.addWidget(label_widget)
        
        # File path display
        file_input = QLineEdit()
        file_input.setReadOnly(True)
        file_input.setPlaceholderText("No file selected")
        file_input.setStyleSheet("""
            QLineEdit {
                background-color: #2b2b2b;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 8px;
                color: #ffffff;
            }
        """)
        
        # Browse button
        browse_btn = QPushButton("Browse")
        browse_btn.setMaximumWidth(80)
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #444444;
                color: white;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        
        # Channel selector
        channel_combo = QComboBox()
        channel_combo.addItems(["Red", "Green", "Blue", "Alpha"])
        if channel:
            index = channel_combo.findText(channel)
            if index >= 0:
                channel_combo.setCurrentIndex(index)
        channel_combo.setMaximumWidth(100)
        channel_combo.setStyleSheet("""
            QComboBox {
                background-color: #2b2b2b;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 6px;
                color: #ffffff;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
            QComboBox QAbstractItemView {
                background-color: #2b2b2b;
                border: 1px solid #444444;
                selection-background-color: #2d8f5c;
                color: #ffffff;
            }
        """)
        
        # Invert checkbox
        invert_check = QCheckBox("Invert")
        invert_check.setStyleSheet("""
            QCheckBox {
                color: #aaaaaa;
                spacing: 5px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                background-color: #2b2b2b;
                border: 1px solid #444444;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #2d8f5c;
                border: 1px solid #2d8f5c;
            }
            QCheckBox::indicator:hover {
                border: 1px solid #555555;
            }
        """)
        
        # Remove button
        remove_btn = QPushButton("×")
        remove_btn.setMaximumWidth(30)
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b3333;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #a33939;
            }
        """)
        
        # Store data in widget
        input_widget.file_path = None
        input_widget.file_input = file_input
        input_widget.channel_combo = channel_combo
        input_widget.invert_check = invert_check
        
        # Connect signals
        def browse_file():
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Texture", "",
                "Image Files (*.png *.jpg *.bmp *.tga);;All Files (*)"
            )
            if file_path:
                input_widget.file_path = file_path
                file_input.setText(Path(file_path).name)
                self.update_preview()
        
        def remove_input():
            self.texture_inputs.remove(input_widget)
            self.inputs_layout.removeWidget(input_widget)
            input_widget.deleteLater()
            self.update_preview()
        
        browse_btn.clicked.connect(browse_file)
        remove_btn.clicked.connect(remove_input)
        channel_combo.currentIndexChanged.connect(self.update_preview)
        invert_check.stateChanged.connect(self.update_preview)
        
        # Add to layout
        input_layout.addWidget(file_input, 3)
        input_layout.addWidget(browse_btn)
        input_layout.addWidget(channel_combo)
        input_layout.addWidget(invert_check)
        input_layout.addWidget(remove_btn)
        
        input_widget.setLayout(input_layout)
        self.inputs_layout.addWidget(input_widget)
        self.texture_inputs.append(input_widget)
    
    def on_destination_browse(self):
        """Open file dialog for destination."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Packed Texture", "",
            "PNG Files (*.png);;All Files (*)"
        )
        if file_path:
            if not file_path.endswith('.png'):
                file_path += '.png'
            self.destination_path = file_path
            self.destination_input.setText(Path(file_path).name)
            self.update_status(f"Destination: {Path(file_path).name}")
    
    def update_status(self, message):
        """Update the status label."""
        self.status_label.setText(message)
    
    def update_preview(self):
        """Generate and display a preview of the combined texture."""
        # Get all inputs with files
        valid_inputs = [inp for inp in self.texture_inputs if inp.file_path]
        
        if not valid_inputs:
            self.preview_label.setText("No preview\n\nSelect textures to see preview")
            self.preview_label.setPixmap(QPixmap())
            return
        
        try:
            # Load images and determine target size
            images = []
            for inp in valid_inputs:
                img = Image.open(inp.file_path).convert('L')
                images.append(img)
            
            # Get max dimensions
            max_width = max(img.width for img in images)
            max_height = max(img.height for img in images)
            target_size = (max_width, max_height)
            
            # Create RGBA channels (initially all zeros)
            array_shape = (max_height, max_width)
            channels = {
                'Red': np.zeros(array_shape, dtype=np.uint8),
                'Green': np.zeros(array_shape, dtype=np.uint8),
                'Blue': np.zeros(array_shape, dtype=np.uint8),
                'Alpha': np.full(array_shape, 255, dtype=np.uint8)  # Default opaque
            }
            
            # Process each input
            for inp in valid_inputs:
                img = Image.open(inp.file_path).convert('L')
                img = img.resize(target_size, Image.Resampling.LANCZOS)
                array = np.array(img, dtype=np.float32)
                
                # Apply inversion if checked
                if inp.invert_check.isChecked():
                    array = 255 - array
                
                array = array.astype(np.uint8)
                
                # Assign to selected channel
                channel_name = inp.channel_combo.currentText()
                channels[channel_name] = array
            
            # Stack channels: R, G, B, A
            rgba_array = np.stack([
                channels['Red'],
                channels['Green'],
                channels['Blue'],
                channels['Alpha']
            ], axis=2).astype(np.uint8)
            
            # Create PIL image
            result = Image.fromarray(rgba_array, 'RGBA')
            
            # Convert to QPixmap for display
            result_bytes = result.tobytes("raw", "RGBA")
            qimage = QImage(result_bytes, result.width, result.height, QImage.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qimage)
            
            # Scale to fit preview area while maintaining aspect ratio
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
    
    def process_textures(self):
        """Process and merge the textures."""
        # Validate that at least one texture is selected and destination is set
        if not self.destination_path:
            QMessageBox.warning(self, "Missing Input", "Please select a destination for the output.")
            return
        
        valid_inputs = [inp for inp in self.texture_inputs if inp.file_path]
        if not valid_inputs:
            QMessageBox.warning(self, "Missing Input", "Please select at least one texture.")
            return
        
        try:
            # Load images and determine target size
            images = []
            for inp in valid_inputs:
                img = Image.open(inp.file_path).convert('L')
                images.append(img)
            
            # Get max dimensions
            max_width = max(img.width for img in images)
            max_height = max(img.height for img in images)
            target_size = (max_width, max_height)
            array_shape = (max_height, max_width)
            
            # Create RGBA channels (initially all zeros, alpha opaque)
            channels = {
                'Red': np.zeros(array_shape, dtype=np.uint8),
                'Green': np.zeros(array_shape, dtype=np.uint8),
                'Blue': np.zeros(array_shape, dtype=np.uint8),
                'Alpha': np.full(array_shape, 255, dtype=np.uint8)
            }
            
            # Process each input
            for inp in valid_inputs:
                img = Image.open(inp.file_path).convert('L')
                img = img.resize(target_size, Image.Resampling.LANCZOS)
                array = np.array(img, dtype=np.float32)
                
                # Apply inversion if checked
                if inp.invert_check.isChecked():
                    array = 255 - array
                
                array = array.astype(np.uint8)
                
                # Assign to selected channel
                channel_name = inp.channel_combo.currentText()
                channels[channel_name] = array
            
            # Stack channels: R, G, B, A
            rgba_array = np.stack([
                channels['Red'],
                channels['Green'],
                channels['Blue'],
                channels['Alpha']
            ], axis=2).astype(np.uint8)
            
            # Create RGBA image
            result = Image.fromarray(rgba_array, 'RGBA')
            
            # Save the result
            result.save(self.destination_path)
            
            self.update_status(f"Success! Saved to {Path(self.destination_path).name}")
            QMessageBox.information(
                self, "Success",
                f"Textures packed successfully!\n\nOutput: {self.destination_path}\nSize: {target_size[0]}x{target_size[1]}"
            )
        
        except FileNotFoundError as e:
            QMessageBox.critical(self, "File Error", f"Could not open file: {str(e)}")
            self.update_status("Error: File not found")
        except ValueError as e:
            QMessageBox.critical(self, "Format Error", f"Invalid image format: {str(e)}")
            self.update_status("Error: Invalid image format")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
            self.update_status(f"Error: {str(e)}")
    
    def apply_dark_theme(self):
        """Apply a modern dark theme to the application."""
        dark_stylesheet = """
            QMainWindow {
                background-color: #1e1e1e;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QLineEdit {
                background-color: #2b2b2b;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 8px;
                color: #ffffff;
                selection-background-color: #2d8f5c;
            }
            QLineEdit:focus {
                border: 1px solid #2d8f5c;
            }
            QPushButton {
                background-color: #444444;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
            QPushButton:pressed {
                background-color: #333333;
            }
            QFileDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QMessageBox {
                background-color: #1e1e1e;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QMessageBox QPushButton {
                min-width: 60px;
            }
        """
        self.setStyleSheet(dark_stylesheet)


def main():
    app = QApplication(sys.argv)
    window = TexturePackerApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
