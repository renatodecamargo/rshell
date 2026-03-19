from plugin.base import RShellPlugin
from core.plugin_manager import PluginManager
from PyQt5 import QtCore, QtWidgets, QtGui
from common.security import decrypt, encrypt
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from plugin.protocol import *
from core.window.resources_rc import *
import json
import shutil
import os
import subprocess

class SessionManagerMenuAction(QtWidgets.QAction):
    def __init__(self, plugin, host_key, menu):
        super().__init__(host_key, menu)
        self.host_key = host_key
        self.plugin = plugin
        self.triggered.connect(self.connect_host)

    def connect_host(self):
        self.plugin.connect_host_by_key(self.host_key)

class SessionManagerToolButton(QtWidgets.QPushButton):
    def __init__(self, plugin):
        super().__init__()
        self.plugin = plugin
        self._setup_button()

    def _setup_button(self):
        self.setToolTip('Connection Manager')
        self.setText(' Sessions')
        self.iconterminal = QtGui.QIcon(":/icons/images/icons/cil-terminal.png")
        self.setIcon(self.iconterminal)
        self.setIconSize(QSize(56,56)) 
        # self.resize(150, 50)
        self.setFixedHeight(60)
        self.setFixedWidth(250)
        self.clicked.connect(self.plugin.show_session_manager)
        
class SessionManagerMenu(QtWidgets.QMenu):
    def __init__(self):
        super().__init__()

    def delete_action(self, index):
        action = self.actions()[index]
        self.removeAction(action)

class IconProvider(QtWidgets.QFileIconProvider):
    def icon(self, fileInfo):
        filename = fileInfo.fileName()
        
        if filename.endswith(".ssh"):
            return QtGui.QIcon("resources\\ssh.png")
        elif filename.endswith(".telnet"):
            return QtGui.QIcon("resources\\telnet.ico")
        elif filename.endswith(".vnc"):
            return QtGui.QIcon("resources\\vnc.ico")
        elif filename.endswith(".postgresql"):
            return QtGui.QIcon("resources\\postgresql.png")
        elif filename.endswith(".oracle"):
            return QtGui.QIcon("resources\\oracle.png")
        return QtWidgets.QFileIconProvider.icon(self, fileInfo)

class SessionInfoWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.resize(600, 600)
        self._setup_dialog()
        self._setup_layout()
        self._setup_host_info_ui()
        self.update_flag = False
        self.root_path = "sessions"

    def set_path(self, path):
        self.root_path = path

    def set_update(self, flag):
        self.update_flag = flag

    def _setup_dialog(self):
        self.setWindowTitle("Connection Info")
        self.setWindowIcon(self.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon))

    def _setup_layout(self):
        self.gridLayout = QtWidgets.QGridLayout()
        self.setLayout(self.gridLayout)

    def _setup_host_info_ui(self):
        self.name_label = QtWidgets.QLabel()
        self.name_label.setText("Name: ")
        self.gridLayout.addWidget(self.name_label, 0, 0, 1, 1)

        self.name_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.name_line, 0, 1, 1, 1)

        self.host_label = QtWidgets.QLabel()
        self.host_label.setText("Host: ")
        self.gridLayout.addWidget(self.host_label, 1, 0, 1, 1)

        self.host_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.host_line, 1, 1, 1, 1)

        self.protocol_label = QtWidgets.QLabel()
        self.protocol_label.setText("Protocol: ")
        self.gridLayout.addWidget(self.protocol_label, 2, 0, 1, 1)

        self.protocol_box = QtWidgets.QComboBox()

        for item in getprotocols():
            self.protocol_box.addItem(item)

        self.protocol_box.currentIndexChanged.connect(self.protocol_change)
        self.gridLayout.addWidget(self.protocol_box, 2, 1, 1, 1)

        self.port_label = QtWidgets.QLabel()
        self.port_label.setText("Port: ")
        self.gridLayout.addWidget(self.port_label, 3, 0, 1, 1)

        self.port_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.port_line, 3, 1, 1, 1)

        self.user_label = QtWidgets.QLabel()
        self.user_label.setText("User: ")
        self.gridLayout.addWidget(self.user_label, 4, 0, 1, 1)

        self.user_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.user_line, 4, 1, 1, 1)

        self.pass_label = QtWidgets.QLabel()
        self.pass_label.setText("Password: ")
        self.gridLayout.addWidget(self.pass_label, 5, 0, 1, 1)

        self.pass_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.pass_line, 5, 1, 1, 1)
        
        self.dbname_label = QtWidgets.QLabel()
        self.dbname_label.setText("DBname: ")
        self.gridLayout.addWidget(self.dbname_label, 6, 0, 1, 1)

        self.dbname_line = QtWidgets.QLineEdit()
        self.gridLayout.addWidget(self.dbname_line, 6, 1, 1, 1)

        self.button_layout = QtWidgets.QHBoxLayout()
        self.gridLayout.addLayout(self.button_layout, 7, 0, 1, -1)

        self.ok_button = QtWidgets.QPushButton()
        self.ok_button.setText(" Save ")
        self.button_layout.addWidget(self.ok_button)
        self.ok_button.clicked.connect(self.save_session)

        self.cancel_button = QtWidgets.QPushButton()
        self.cancel_button.setText(" Cancel ")
        self.button_layout.addWidget(self.cancel_button)
        self.cancel_button.clicked.connect(self.cancel_session)
        
        self.protocol_change()

    def protocol_change(self):
        protocol = self.protocol_box.currentText()
        
        fields = getprotocolfields(protocol)
        self.user_label.show()
        
        if 'host' in fields:
            self.host_line.show()
            self.host_label.show()
        else:
            self.host_line.hide()
            self.host_label.hide()
        
        if 'user' in fields:
            self.user_line.show()
            self.user_label.show()
        else:
            self.user_line.hide()
            self.user_label.hide()
            
        if 'password' in fields:
            self.pass_label.show()
            self.pass_line.show()
        else:
            self.pass_label.hide()
            self.pass_line.hide()

        if 'dbname' in fields:
            self.dbname_line.show()
            self.dbname_label.show()
        else:
            self.dbname_line.hide()
            self.dbname_label.hide()
            
        if 'port' in fields:
            self.port_line.show()
            self.port_label.show()
        else:
            self.port_line.hide()
            self.port_label.hide()

    def cancel_session(self):
        self.close()

    def get_index_by_protocol(self, protocol):
        return getprotocolid(protocol)

    def load_host_info(self, host_info):
        self.name_line.setText(host_info['name'])
        self.host_line.setText(host_info['host'])
        self.dbname_line.setText(host_info['dbname'])
        self.port_line.setText(host_info['port'])
        self.pass_line.setText(host_info['password'])
        self.user_line.setText(host_info['user'])
        self.protocol_box.setCurrentIndex(self.get_index_by_protocol(host_info['protocol']))
        self.loaded_host_info = host_info

    def get_host_info_by_ui(self):
        protocol = self.protocol_box.currentText().lower()
        default_port = getprotocolport(protocol)
        name = self.name_line.text()
        host = self.host_line.text()
        port = self.port_line.text() or default_port
        user = self.user_line.text() or None
        dbname = self.dbname_line.text() or None
        password = self.pass_line.text() or None
        
        host_info = {
            "name": name,
            "host": host,
            "port": port,
            "user": user,
            "dbname": dbname,
            "password": password,
            "protocol": protocol
        }
        return host_info
    
    def save_session_file(self,file_path,content):
        with open(file_path, "w+") as file:
            file.write(content)
        self.close()        

    def save_session(self):
        host_info = self.get_host_info_by_ui()
        if not host_info:
            return

        file_name = "%(name)s.%(protocol)s" % host_info
        content = encrypt(json.dumps(host_info)).decode()
        file_path = "{0}/{1}".format(self.root_path, file_name)

        if self.update_flag:
            old_file_name = "%(name)s.%(protocol)s" % self.loaded_host_info
            if file_name == old_file_name:
                self.save_session_file(file_path, content)
                return
            else:
                if os.path.exists(file_path):
                    QtWidgets.QMessageBox.warning(self, "warning", "Server already exists")
                    return
                os.remove("{0}/{1}".format(self.root_path, old_file_name))
        else:
            if os.path.exists(file_path):
                QtWidgets.QMessageBox.warning(self, "warning", "Server already exists")
                return
            self.save_session_file(file_path, content)

class CreateDirWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)        
        self._setup_dialog()
        self._setup_layout()
        self._setup_ui()
        self.root_path = "sessions"
        self.update_flag = False
        self.old_dir_path = None

    def update_dir(self, dir_path, dir_name):
        self.setWindowTitle("Update")
        self.update_flag = True
        self.old_dir_path = dir_path
        self.dir_name_line.setText(dir_name)

    def _setup_dialog(self):
        self.setWindowTitle("Create")
        self.setWindowIcon(self.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon))

    def _setup_layout(self):
        self.h_layout = QtWidgets.QHBoxLayout()
        self.setLayout(self.h_layout)

    def _setup_ui(self):
        self.dir_name_line = QtWidgets.QLineEdit()
        self.dir_name_line.setPlaceholderText("New Directory")
        self.h_layout.addWidget(self.dir_name_line)

        self.ok_button = QtWidgets.QPushButton()
        self.ok_button.setText("Confirm")
        self.h_layout.addWidget(self.ok_button)

        self.ok_button.clicked.connect(self.create_dir)

    def set_path(self, path):
        self.root_path = path

    def create_dir(self):
        if not self.update_flag:
            dir_name = self.dir_name_line.text()
            dir_path = self.root_path + "/" + dir_name
            os.mkdir(dir_path)
            self.close()
        else:
            new_dir_path = self.root_path + "/" + self.dir_name_line.text()
            os.rename(self.old_dir_path, new_dir_path)
            self.close()

class SessionManagerWindow(QtWidgets.QDialog):
    def __init__(self, plugin, parent=None):
        super().__init__(parent)
        self.plugin = plugin
        self.resize(600, 600)
        self.sessions = []
        self._setup_dialog()
        self._setup_layout()
        self._setup_buttons()
        self._setup_session_list()
        self._setup_session_manage_menu()
        self._setup_session_manager_dir_menu()

    def _setup_dialog(self):
        self.setWindowTitle("My Connections")
        self.setWindowIcon(self.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon))

    def _setup_layout(self):
        self.layout_v = QtWidgets.QVBoxLayout()
        self.button_layout = QtWidgets.QHBoxLayout()
        self.button_layout.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.layout_v.addLayout(self.button_layout)
        self.setLayout(self.layout_v)

    def _setup_buttons(self):
        self.iconterminal = QtGui.QIcon(":/icons/images/icons/cil-terminal.png")
        self.create_button = QtWidgets.QPushButton()
        self.create_button.setFixedHeight(60)
        self.create_button.setFixedWidth(250)
        self.create_button.setText("Session")
        self.create_button.setIcon(self.iconterminal)
        self.button_layout.addWidget(self.create_button)
        self.create_button.clicked.connect(self.create_session)
        
        self.create_dir_action = QtWidgets.QPushButton()
        self.create_dir_action.setFixedHeight(60)
        self.create_dir_action.setFixedWidth(250)
        self.create_dir_action.setText("New Dir")
        self.button_layout.addWidget(self.create_dir_action)
        self.create_dir_action.clicked.connect(self.create_dir)        

        self.open_dir_button = QtWidgets.QPushButton()
        self.open_dir_button.setFixedHeight(60)
        self.open_dir_button.setFixedWidth(250)
        self.open_dir_button.setText("Open Dir")
        self.button_layout.addWidget(self.open_dir_button)
        self.open_dir_button.clicked.connect(self.open_dir)

    def open_dir(self):
        QtGui.QDesktopServices.openUrl(QtCore.QUrl().fromLocalFile(self.file_model.rootPath()))

    def create_dir(self):
        try:
            current_index = self.view.currentIndex()
            file_path = self.file_model.filePath(current_index)
            if not file_path:
                file_path = "sessions"
            elif not self.file_model.isDir(current_index):
                file_path = self.file_model.filePath(current_index.parent())
            self.create_dir_window = CreateDirWindow(self)
            self.create_dir_window.set_path(file_path)
            self.create_dir_window.show()
        except:
            pass

    def update_session(self):
        try:
            current_index = self.view.currentIndex()
            if self.file_model.isDir(current_index):
                self.update_dir(current_index)
            else:
                file_path = self.file_model.filePath(current_index)
                parent_path = self.file_model.filePath(current_index.parent())
                with open(file_path, 'r') as file:
                    hosts_text = file.read()
                    hosts_json_text = decrypt(hosts_text.encode())
                    host_info = json.loads(hosts_json_text)
                    file_name = self.file_model.fileName(current_index)
                    name, extension = os.path.splitext(file_name)
                    host_info['name'] = name
                    self.session_info_window = SessionInfoWindow(self)
                    self.session_info_window.load_host_info(host_info)
                    self.session_info_window.set_path(parent_path)
                    self.session_info_window.set_update(True)
                    self.session_info_window.show()
        except:
            pass

    def update_dir(self, index):
        try:
            dir_path = self.file_model.filePath(index)
            self.create_dir_window = CreateDirWindow(self)
            self.create_dir_window.set_path(self.file_model.filePath(index.parent()))
            self.create_dir_window.update_dir(dir_path, self.file_model.fileName(index))
            self.create_dir_window.show()
        except:
            pass

    def create_session(self):
        try:
            current_index = self.view.currentIndex()
            self.session_info_window = SessionInfoWindow(self)
            if current_index.row() >= 0:
                if self.file_model.isDir(current_index):
                    self.session_info_window.set_path(self.file_model.filePath(current_index))
                else:
                    self.session_info_window.set_path(self.file_model.filePath(current_index.parent()))

            self.session_info_window.show()
        except:
            pass

    def root_dir_menu_exec(self, position):
        try:
            action = self.root_dir_session_menu.exec_(self.view.mapToGlobal(position))
            if action == self.root_create_dir_action:
                self.create_dir_window = CreateDirWindow(self)
                self.create_dir_window.set_path("sessions")
                self.create_dir_window.show()

            elif action == self.root_create_session_action:
                self.session_info_window = SessionInfoWindow(self)
                self.session_info_window.show()
        except:
            pass

    def dir_menu_exec(self, position):
        try:
            action = self.dir_session_menu.exec_(self.view.mapToGlobal(position))
            current_index = self.view.indexAt(position)
            if action == self.create_dir_action:
                file_path = self.file_model.filePath(current_index)
                self.create_dir_window = CreateDirWindow(self)
                self.create_dir_window.set_path(file_path)
                self.create_dir_window.show()
            elif action == self.delete_dir_action:
                self.delete_action_handler(current_index)
            elif action == self.create_session_action:
                self.session_info_window = SessionInfoWindow(self)
                file_path = self.file_model.filePath(current_index)
                self.session_info_window.set_path(file_path)
                self.session_info_window.show()
            elif action == self.update_dir_action:
                self.update_session()
        except:
            pass

    def delete_action_handler(self, current_index):
        try:
            file_path = self.file_model.filePath(current_index)
            if self.file_model.isDir(current_index):
                shutil.rmtree(file_path)
            else:
                os.remove(file_path)
        except:
            pass

    def session_menu_exec(self, current_index, position):
        action = self.session_manage_menu.exec_(self.view.mapToGlobal(position))
        if action == self.delete_action:
            self.delete_action_handler(current_index)
        elif action == self.update_action:
            self.update_session()

    def session_right_click(self, position):
        try:
            current_index = self.view.indexAt(position)
            if current_index.row() < 0:
                self.root_dir_menu_exec(position)
            else:
                if self.file_model.isDir(current_index):
                    self.dir_menu_exec(position)
                else:
                    self.session_menu_exec(current_index, position)
        except:
            pass

    def session_double_click_action(self, qModelIndex):
        try:
            if self.file_model.isDir(qModelIndex):
                return

            self.close()
            file_path = self.file_model.filePath(qModelIndex)
            with open(file_path, 'r') as file:
                hosts_text = file.read()
                hosts_json_text = decrypt(hosts_text.encode())
                host_info = json.loads(hosts_json_text)
                self.plugin.connect_host(host_info)
        except:
            pass

    def _setup_session_list(self):
        file_model = QtWidgets.QFileSystemModel()
        self.file_model = file_model
        file_model.setRootPath('sessions')
        file_model.setIconProvider(IconProvider())
        self.view = QtWidgets.QTreeView(self)
        self.view.setSortingEnabled(True)
        self.view.setModel(file_model)
        for i in range(1, file_model.columnCount()):
            self.view.hideColumn(i)

        self.view.setHeaderHidden(True)
        self.view.setRootIndex(file_model.index('sessions'))
        self.layout_v.addWidget(self.view)

        self.view.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.view.customContextMenuRequested.connect(self.session_right_click)
        self.view.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.view.doubleClicked.connect(self.session_double_click_action)

    def _setup_session_manage_menu(self):
        self.session_manage_menu = QtWidgets.QMenu()
        self.delete_action = self.session_manage_menu.addAction("Delete Conn")
        self.update_action = self.session_manage_menu.addAction("Edit Conn")

    def _setup_session_manager_dir_menu(self):
        self.root_dir_session_menu = QtWidgets.QMenu()
        self.root_create_session_action = self.root_dir_session_menu.addAction("New Session")
        self.root_create_dir_action = self.root_dir_session_menu.addAction("New Directory")

        self.dir_session_menu = QtWidgets.QMenu()
        self.create_session_action = self.dir_session_menu.addAction("New Session")
        self.create_dir_action = self.dir_session_menu.addAction("New Directory")
        self.delete_dir_action = self.dir_session_menu.addAction("Delete Conn")
        self.update_dir_action = self.dir_session_menu.addAction("Edit Conn")

class SessionManagerPlugin(RShellPlugin):
    name = "SessionManager"

    def __init__(self, main_win):
        super().__init__(main_win)
        self.hosts_info = {}
        self.session_manager_window = None

    def start(self):
        self._setup_toolbar_button()
        # self._setup_host_menu()

    def _setup_toolbar_button(self):
        self.toolbar_button = SessionManagerToolButton(self)
        self.add_to_toolbar(self.toolbar_button)

    def show_session_manager(self):
        try:
            self.session_manager_window = SessionManagerWindow(self, self.main_win)
            self.session_manager_window.exec()
        except:
            pass

    def get_hosts_record(self):
        return list(self.hosts_info.keys())

    def gen_host_key(self, host_info):
        host = host_info['host']
        user = host_info['user']
        port = host_info['port']
        protocol = host_info['protocol']
        if protocol == 'vnc':
            host = "{0}:{1}".format(host, port)
        host_key = "[{0}] {1}".format(protocol, host)
        if user:
            host_key = "{0} ({1})".format(host_key, user)
        return host_key

    def add_host(self, host_info):
        if not host_info.get('name'):
            host_info['name'] = host_info.get("host")
        self.session_info = SessionInfoWindow(self.main_win)
        self.session_info.load_host_info(host_info)
        self.session_info.show()

    def connect_host(self, host_info):
        try:
            pluginname = getpluginname(host_info.get("protocol"))
            tab_plugin = PluginManager().get_plugin(pluginname)
            print(pluginname,tab_plugin)
            tab_manager_plugin = PluginManager().get_plugin("TabManager")
            tab_cls = tab_plugin.get_tab_cls()
            tab_manager_plugin.tab_create(tab_cls, host_info=host_info)
        except:
            import traceback
            traceback.print_exc()