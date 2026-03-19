from plugin.base import RShellPlugin
from core.plugin_manager import PluginManager
from common.utils import do_in_thread
from PyQt5 import QtCore, QtWidgets
from plugin.protocol import *
import json

class QuickConnectPlugin(RShellPlugin):
    name = "QuickConnect"

    def __init__(self, main_win):
        super().__init__(main_win)
        self.session_manager_plugin = None

    def start(self):
        self._setup_toolbar()

    def protocol_change(self, index):
        protocol = self.protocol_box.currentText().lower()
        fields = getprotocolfields(protocol)
        if 'host' in fields:
            self.host_line_edit.show()
        else:
            self.host_line_edit.hide()
        
        if 'user' in fields:
            self.user_line_edit.show()
        else:
            self.user_line_edit.hide()
            
        if 'password' in fields:
            self.pass_line_edit.show()
        else:
            self.pass_line_edit.hide()

        if 'dbname' in fields:
            self.dbname_line_edit.show()
        else:
            self.dbname_line_edit.hide()
            
        if 'port' in fields:
            self.port_line_edit.show()
        else:
            self.port_line_edit.hide()

        self.port_line_edit.setPlaceholderText(getprotocolport(protocol))

    def _setup_toolbar(self):
        self.protocol_box = QtWidgets.QComboBox()
        self.protocol_box.setFixedWidth(200)
        
        for item in getprotocols():
            self.protocol_box.addItem(item)
        
        self.protocol_box.currentIndexChanged.connect(self.protocol_change)
        self.add_to_toolbar(self.protocol_box)

        self.host_line_edit = QtWidgets.QLineEdit()
        self.add_to_toolbar(self.host_line_edit)
        self.host_line_edit.setPlaceholderText("host")
        self.host_line_edit.setFixedWidth(200)
        #self.host_line_edit.returnPressed.connect(self.connect_host)
        
        self.dbname_line_edit = QtWidgets.QLineEdit()
        self.add_to_toolbar(self.dbname_line_edit)
        self.dbname_line_edit.setPlaceholderText("dbname")
        self.dbname_line_edit.setFixedWidth(200)
        #self.dbname_line_edit.returnPressed.connect(self.connect_host)        

        self.user_line_edit = QtWidgets.QLineEdit()
        self.add_to_toolbar(self.user_line_edit)
        self.user_line_edit.setPlaceholderText("user")
        self.user_line_edit.setFixedWidth(200)
        #self.user_line_edit.returnPressed.connect(self.connect_host)

        self.pass_line_edit = QtWidgets.QLineEdit()
        self.add_to_toolbar(self.pass_line_edit)
        self.pass_line_edit.setPlaceholderText("password")
        self.pass_line_edit.setFixedWidth(200)
        #self.pass_line_edit.returnPressed.connect(self.connect_host)

        self.port_line_edit = QtWidgets.QLineEdit()
        self.add_to_toolbar(self.port_line_edit)
        self.port_line_edit.setFixedWidth(100)
        #self.port_line_edit.returnPressed.connect(self.connect_host)
        self.protocol_change(0)
        
        self.connect_session_button = QtWidgets.QPushButton()
        # self.save_session_button.setPopupMode(self.save_session_button.MenuButtonPopup)
        self.connect_session_button.setFixedHeight(60)
        self.connect_session_button.setFixedWidth(150)
        self.connect_session_button.setText(" Connect ")
        self.add_to_toolbar(self.connect_session_button)
        self.connect_session_button.clicked.connect(self.connect_host)
        
        self.save_session_button = QtWidgets.QPushButton()
        self.save_session_button.setFixedHeight(60)
        self.save_session_button.setFixedWidth(150)
        self.save_session_button.setText(" Save ")
        self.add_to_toolbar(self.save_session_button)
        self.save_session_button.clicked.connect(self.save_to_session_manager)        

    def get_session_manager_plugin(self):
        if not self.session_manager_plugin:
            self.session_manager_plugin = PluginManager().get_plugin("SessionManager")

    def clear_line_edit(self):
        self.host_line_edit.clear()
        self.port_line_edit.clear()
        self.user_line_edit.clear()
        self.pass_line_edit.clear()
        self.dbname_line_edit.clear()

    def get_host_info_from_ui(self):
        protocol = self.protocol_box.currentText().lower()
        default_port = getprotocolport(protocol)
        host = self.host_line_edit.text() 
        port = self.port_line_edit.text() or default_port
        user = self.user_line_edit.text() or None
        password = self.pass_line_edit.text() or None
        dbname = self.dbname_line_edit.text() or None
        
        self.clear_line_edit()
        
        return {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "dbname": dbname,
            "protocol": protocol
        }

    def check_host_info(self, host_info):
        fields = getprotocolfields(host_info.get('protocol'))
        for key, value in host_info.items():
            if not value:
                if key not in fields:
                    continue
                self.box_info("Missing %s for %s configuration !!!" % ( key, host_info.get('protocol')))
                return False
        return True

    def save_to_session_manager(self):
        host_info = self.get_host_info_from_ui()
        if not self.check_host_info(host_info):
            return
        self.get_session_manager_plugin()
        self.session_manager_plugin.add_host(host_info)

    def connect_host(self):
        host_info = self.get_host_info_from_ui()
        if not self.check_host_info(host_info):
            return
        self.get_session_manager_plugin()
        self.session_manager_plugin.connect_host(host_info)
