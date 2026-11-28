import sys

from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow


STYLE = """
QWidget { background: #101419; color: #e8ecee; font-family: 'Avenir Next', 'Segoe UI', sans-serif; font-size: 13px; }
dQFrame#panel QWidget { background: transparent; }
QLabel#brand { color: #f4c96b; font-size: 19px; font-weight: 700; }
QLabel#section { color: #9faeb5; font-size: 11px; font-weight: 700; }
QLabel#timer { font-size: 42px; font-weight: 600; color: #f5f7f4; }
QLabel#status { color: #ef8276; font-weight: 700; }
QLabel#muted { color: #9aa9b0; font-size: 11px; }
QLabel#audioTitle { font-size: 16px; font-weight: 600; }
QLabel#statValue { font-size: 20px; font-weight: 600; color: #edf1ed; }
QPushButton { background: #2c353d; border: 1px solid #46525a; border-radius: 4px; padding: 8px 14px; font-weight: 600; }
QFrame#panel QPushButton { background: #2c353d; }
QPushButton:hover { background: #3a4850; }
QPushButton:disabled { color: #68747b; background: #222a30; }
QPushButton#primary, QFrame#panel QPushButton#primary { background: #70d6c2; color: #102422; border-color: #70d6c2; }
QPushButton#primary:disabled, QFrame#panel QPushButton#primary:disabled { background: #344b49; color: #81918d; border-color: #344b49; }
QLineEdit, QSpinBox { background: #222a31; border: 1px solid #414d54; border-radius: 4px; padding: 7px; }
QSlider::groove:horizontal { height: 4px; background: #47545b; border-radius: 2px; }
QSlider::handle:horizontal { background: #70d6c2; width: 12px; margin: -4px 0; border-radius: 6px; }
"""


def main():
    application = QApplication(sys.argv)
    application.setApplicationName("Key2ADOFAI")
    application.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    sys.exit(main())