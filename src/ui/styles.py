"""
Centralized stylesheet definitions.
Single Responsibility: Manages all application styling.
"""


class Styles:
    """Centralized color palette and stylesheet definitions."""
    
    # Color palette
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
        """Return stylesheet for input fields."""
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
    def button(bg_color: str, hover_color: str, pressed_color: str = None) -> str:
        """Return stylesheet for buttons."""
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
        """Return stylesheet for comboboxes."""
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
        """Return stylesheet for checkboxes."""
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
    
    @staticmethod
    def tab_widget() -> str:
        """Return stylesheet for QTabWidget / QTabBar."""
        return f"""
            QTabWidget::pane {{
                border: 1px solid {Styles.BORDER};
                border-top: none;
                background-color: {Styles.DARK_BG};
            }}
            QTabBar::tab {{
                background-color: {Styles.MEDIUM_BG};
                color: {Styles.TEXT_SECONDARY};
                border: 1px solid {Styles.BORDER};
                border-bottom: none;
                padding: 10px 24px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }}
            QTabBar::tab:selected {{
                background-color: {Styles.DARK_BG};
                color: {Styles.TEXT_PRIMARY};
                border-bottom: 2px solid {Styles.ACCENT_BLUE};
            }}
            QTabBar::tab:hover:!selected {{
                background-color: {Styles.BORDER};
                color: {Styles.TEXT_PRIMARY};
            }}
        """

    @staticmethod
    def main_window() -> str:
        """Return stylesheet for main window."""
        return f"""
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
        """
