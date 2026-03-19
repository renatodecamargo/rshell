from plugin.base import RShellPlugin
from PyQt5 import QtCore, QtWidgets
import traceback
from common.utils import do_in_thread
import time
from threading import Lock

class OraclePlugin(RShellPlugin):
    name = "OracleTab"

    def __init__(self, main_win):
        super().__init__(main_win)

    def get_tab_cls(self):
        return OracleTab

    def close(self):
        pass
