from PyQt5 import QtWidgets, QtGui, QtCore
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from core.plugin_manager import PluginManager
from core.window.toolbar import RShellToolBar
from core.window.resources_rc import *

class RShellWindow(QtWidgets.QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self._setup_win_base()
        self._setup_layout()
        self._setup_toolbar()
        self._setup_Ui(self)

    def _setup_win_base(self):
        self.setObjectName("Rshell")
        self.setWindowTitle("Rshell")
        self.setWindowIcon(QtGui.QIcon('resources/shell.ico'))
        self.resize(1500, 1400)
        self.setMinimumSize(1500, 1400)

    def _setup_layout(self):
        self.centralwidget = QtWidgets.QWidget()
        self.setCentralWidget(self.centralwidget)
        
        self.gridLayout = QtWidgets.QGridLayout(self.centralwidget)
        self.gridLayout.setContentsMargins(0, 0, 0, 0)

        # Toolbar
        self.layout_header = QtWidgets.QHBoxLayout()
        self.layout_header.setContentsMargins(0, 0, 0, 0)
  
        self.layout_body = QtWidgets.QVBoxLayout()
        self.gridLayout.addLayout(self.layout_header, 0, 0, 1, -1)
        self.gridLayout.addLayout(self.layout_body, 1, 0, 1, -1)

        self.setLayout(self.gridLayout)

    def start_plugins(self, plugins):
        plugin_manager = PluginManager()
        plugin_manager.set_main_win(self)
        plugin_manager.start_plugins(plugins)

    def _setup_toolbar(self):
        self.toolbar = RShellToolBar(self)
        self.layout_header.addWidget(self.toolbar)

    def add_to_toolbar(self, widget):
        self.toolbar.addWidget(widget)

    def add_to_body(self, widget):
        self.layout_body.addWidget(widget)

    def closeEvent(self, event):
        PluginManager().close()
        
    def _setup_Ui(self, MainWindow):
        pass