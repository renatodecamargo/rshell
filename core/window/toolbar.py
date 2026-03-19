from PyQt5 import QtWidgets, QtGui, QtCore

class RShellToolBar(QtWidgets.QWidget):
    def __init__(self, main_win):
        super().__init__()
        self.main_win = main_win
        self._setup_layout()

    def _setup_layout(self):
        self.layout_h = QtWidgets.QHBoxLayout()
        self.layout_h.setContentsMargins(0, 0, 0, 0)
        self.layout_h.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.setLayout(self.layout_h)

    def addWidget(self, widget):
        # widget.setParent(self)
        self.layout_h.addWidget(widget)