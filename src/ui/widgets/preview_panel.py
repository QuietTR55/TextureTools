"""
Preview panel widget.
Single Responsibility: Displays the preview of the combined texture.
"""

from PIL import Image
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap, QImage
from src.ui.styles import Styles


class PreviewPanel(QWidget):
    """Widget for displaying texture preview."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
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
        self.preview_label.setText("No preview\n\nSelect textures to see preview")
        self.preview_label.setPixmap(QPixmap())
    
    def update_preview(self, rgba_image: Image.Image):
        try:
            result_bytes = rgba_image.tobytes("raw", "RGBA")
            qimage = QImage(
                result_bytes, 
                rgba_image.width, 
                rgba_image.height, 
                QImage.Format_RGBA8888
            )
            pixmap = QPixmap.fromImage(qimage)
            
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
