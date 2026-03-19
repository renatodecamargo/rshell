from plugin.manager import enable_plugins
import sys
import os
import traceback
from PyQt5 import QtWidgets
from core.window.main import RShellWindow
from PyQt5.QtWidgets import QApplication

os.environ["QT_FONT_DPI"] = "96" # FIX Problem for High DPI and Scale above 100%

def handle_exception(exc_type, exc_value, exc_tb):
    tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    with open("resources/crash.log", "a+") as file:
        file.write(tb)
    QtWidgets.QMessageBox.warning(main_win, "Traceback", tb)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    with open("style.qss", "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)
            
    main_win = RShellWindow()    
    main_win.start_plugins(enable_plugins)
    main_win.show()
    sys.excepthook = handle_exception 
    sys.exit(app.exec())