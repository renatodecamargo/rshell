from plugin.base        import RShellPlugin
from plugin.tab_manager import RShellTab
from PyQt5              import QtCore, QtWidgets, QtSql, QtGui
from PyQt5.Qt           import QAbstractTableModel, Qt, QWidget, QSizePolicy, QTextDocument, QSize
from PyQt5.QtCore       import pyqtSignal
from common.utils       import do_in_thread
from threading          import Lock
from core.window.resources_rc import *
from syntax_highlighter import sql as SQLHighlighter

import traceback
import time
import os.path
from psycopg2 import *
import logging

class ConnectionModel(QAbstractTableModel):
    executed = pyqtSignal(str, name="executed")
    connected = pyqtSignal(str, name="connected")
    disconnected = pyqtSignal()
    fetch_changed = pyqtSignal(bool, name="fetch_changed")

    def __init__(self, parent):
        super().__init__(parent)

        # Stores connection object
        self.con = None
        self.cur = None

        self._headers = []
        self._data = []
        self._row_count = 0
        self._column_count = 0

    def connect(self, host_info):
        # Disconnect from old connection, if any
        self.disconnect()
        # Strip connection string of missed whitespaces

        try:
            self.con = connect(
                dbname = host_info['dbname'],
                user = host_info['user'],
                host = host_info['host'],
                password = host_info['password']
            )
            print("Connection established !!!")
            # self.con.row_factory = dict_row
        except Exception as err:
            print("Connect() error: %s", err)
            self.con = None

    def disconnect(self):
        # Attempt to disconnect
        if self.cur:
            self.cur.close()
            self.cur = None
        if self.con:
            self.con.close()
            self.con = None

    def execute(self, query):
        self.cur = self.con.cursor()
        self.cur.execute(query)
        print(f"row count: {self.cur.rowcount}")
        self._data = []
        
        # Fetch first row
        first_row = self.cur.fetchone()
        if first_row:
            # Fetch first row
            self.beginResetModel()
            self._column_count = len(first_row)
            print(f"column count: {self._column_count}")
            self._headers = [h[0] for h in self.cur.description]
            print(f"headers: {self._headers}")
            nrow = []
            for col in first_row:
                if col is None:
                    col = "NULL"
                print(str(col))
                nrow.append(str(col))
            self._data.append(nrow)
            self._row_count = 1
            self.endResetModel()
            # Fetch additional rows
            self.fetch_more()
        else:
            # Try to read from Cursor.description if zero rows
            # returned
            self.beginResetModel()
            if self.cur.description:
                self._headers = [h[0] for h in self.cur.description]
                print(f"headers: {self._headers}")
                self._column_count = len(self._headers)
            else:
                self._headers = []
                self._column_count = 0
            self._row_count = 0
            self._data = []
            self.endResetModel()

        # self.executed.emit("Executed: " + query)

    def fetch_more(self):
        limit = 500
        # Try to fetch more
        more = self.cur.fetchmany(limit)
        print(f"fetched {len(more)} rows in fetch_more call")
        if len(more) > 0:
            self.beginResetModel()
            count = self._row_count + len(more)
            print(f"fetched {count} rows in total")
            for row in more:
                nrow = []
                i = 0
                for col in row:
                    if col is None:
                        col = "NULL"
                    nrow.append(str(col))
                    i += 1
                self._data.append(nrow)
            self._row_count = count
            self.endResetModel()
        # Disable further fetching if less rows than
        # that fetching window is returned
        # And enable otherwise
        
        print(self._data)
        self.fetch_changed.emit(len(more) >= limit)

    def commit(self):
        self.con.commit()
        self.executed.emit("Committed")
        print("Commit")

    def rollback(self):
        self.con.rollback()
        self.executed.emit("Rollback")
        print("Rollback")

    def rowCount(self, parent):
        return self._row_count

    def columnCount(self, parent):
        return self._column_count

    def headerData(self, section, orientation, role):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if len(self._headers) > 0:
                return self._headers[section]
        return None

    def data(self, index, role):
        if index.isValid() and role == Qt.DisplayRole:
            return self._data[index.row()][index.column()]
        return None

class PostgresTab(RShellTab):
    def __init__(self, index, tab_widget, host_info, parent=None):
        super().__init__(index, tab_widget, parent)
        self.host_info = host_info
        self.host_name = host_info.get('name')
        self.host = host_info.get("host")
        self.user = host_info.get("user")
        self.port = host_info.get("port")
        self.protocol = host_info.get("protocol")
        self.password = host_info.get("password")
        self.title = self.host_name or self.host
        
        self.is_processing_highlighting = False
        self.model = ConnectionModel(self)
        self.model.connect(host_info)
        self._setup_layout()    

    def get_tab_cls(self):
        return PostgresqlTab
    
    def _setup_layout(self):
        # Declare main vertical layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Initialize control toolbar
        # control_bar = self.build_control_bar()
        # layout.addWidget(control_bar)
        
        # Initialize workspace

        
        workspace = self.build_workspace()
        # layout.addWidget(workspace)
 
        treeview = QtWidgets.QTreeView(self)
 
        splitter = QtWidgets.QSplitter(self)
        splitter.setOrientation(Qt.Horizontal)
        splitter.sizePolicy().setVerticalPolicy(QSizePolicy.Maximum)
        splitter.addWidget(treeview)
        splitter.addWidget(workspace)
        splitter.setSizes([100, 900])
        layout.addWidget(splitter)
        
        # self.frame = QtWidgets.QFrame(self)
        # self.frame.setHeight(20)
        # self.frame.setStyleSheet("background-color: rgb(25, 25, 25)")
        # self.frame.setFrameStyle(QtWidgets.QFrame.Box | QtWidgets.QFrame.Raised)
        
        # self.frame = QtWidgets.QFrame(self)
        # self.frame.setFrameShape(QtWidgets.QFrame.HLine)
        # self.frame.setFrameShadow(QtWidgets.QFrame.Sunken)
        # self.frame.setMinimumSize(QSize(20000, 60))
        # self.frame.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Fixed)
        # self.frame.setStyleSheet("background-color:gray")
        
        
        # self.icon = QtGui.QIcon(":/icons/images/icons/cil-media-play.png")
        # pb = QtWidgets.QPushButton("Texto",self.frame)
        # pb.setIconSize(QtCore.QSize(56,56))
        # pb.setIcon(self.icon)
        # teHelpBox = QtWidgets.QTextEdit( self.frame )
        # teHelpBox.setPlainText( "Now is the time" )
        status = QtWidgets.QVBoxLayout(self)
        status.setContentsMargins(0, 0, 0, 0)
        
        # layout.addWidget(self.frame)
        
        self.setLayout(layout)
        
    # def build_control_bar(self):
    #     # Add control bar
    #     control_row_layout = QtWidgets.QHBoxLayout(self)
    #     control_row_layout.setContentsMargins(0, 0, 0, 0)

    #     # DB type combo box
    #     db_combo_box = QtWidgets.QComboBox(self)
    #     for dbname in CONNECTION_STRING_SUPPORTED_DB_NAMES:
    #         db_combo_box.addItem(dbname)
    #     control_row_layout.addWidget(db_combo_box)

    #     # Connection string
    #     self.connection_line = QtWidgets.QLineEdit(self)
    #     self.connection_line.setPlaceholderText(CONNECTION_STRING_PLACEHOLDER)
    #     self.connection_line.setText(CONNECTION_STRING_DEFAULT)
    #     control_row_layout.addWidget(self.connection_line)

    #     # Connection button
    #     connection_button = QtWidgets.QPushButton(self)
    #     connection_button.setText(QUERY_CONTROL_CONNECT_BUTTON_TEXT)
    #     connection_button.clicked.connect(self.on_connect_click)
    #     control_row_layout.addWidget(connection_button)

    #     # Add contol row as a first widget in a column
    #     control_row = QWidget(self)
    #     control_row.setLayout(control_row_layout)
    #     return control_row

    def build_workspace(self):
        # Create a splitter consisting of query edit and table view
        splitter = QtWidgets.QSplitter(self)
        splitter.setOrientation(Qt.Vertical)
        splitter.sizePolicy().setVerticalPolicy(QSizePolicy.Maximum)
        
        # Initialize query edit
        query_edit = self.build_query_text_edit()

        # Disable query control buttons by default
        self.on_disconnected()
        splitter.addWidget(query_edit)

        # Initialize result desiplaying widgets
        results_widget = self.build_results_widget()
        splitter.addWidget(results_widget)
        splitter.setSizes([100, 900])
        return splitter
    
    def build_query_text_edit(self):
        # Add layouts
        query_edit_layout = QtWidgets.QVBoxLayout(self)
        query_edit_layout.setContentsMargins(0, 0, 0, 0)
        query_control_layout = QtWidgets.QHBoxLayout(self)
        query_control_layout.setContentsMargins(0, 0, 0, 0)

        self.icon = QtGui.QIcon(":/icons/images/icons/cil-media-play.png")
        self.query_execute_button = QtWidgets.QPushButton("Exec", self)
        self.query_execute_button.setFixedHeight(60)
        self.query_execute_button.setFixedWidth(200)
        self.query_execute_button.setIconSize(QtCore.QSize(56,56))
        self.query_execute_button.setIcon(self.icon)
        self.query_execute_button.clicked.connect(self.on_execute_click)
        query_control_layout.addWidget(self.query_execute_button)
        
        self.limit_label = QtWidgets.QLabel("Limit", self)
        self.limit_label.setFixedWidth(100)
        query_control_layout.addWidget(self.limit_label)
        
        self.limit_line = QtWidgets.QLineEdit(self)
        self.limit_line.setFixedWidth(100)
        self.limit_line.setText('500')
        query_control_layout.addWidget(self.limit_line)

        # Build control strip widget
        query_control = QWidget(self)
        query_control.setLayout(query_control_layout)
        query_edit_layout.addWidget(query_control)

        # Initialize query edit document for text editor
        # and use SQL Highlighter CSS styles for it.
        self.query_text_edit_document = QTextDocument(self)
        self.query_text_edit_document.setDefaultStyleSheet(SQLHighlighter.style())

        self.query_text_edit = QtWidgets.QTextEdit(self)
        self.query_text_edit.setDocument(self.query_text_edit_document)
        self.query_text_edit.textChanged.connect(self.on_query_changed)
        self.query_text_edit.setText("select dat_mov_tran, num_seq_unc from swcapt.tbsw0030")
        query_edit_layout.addWidget(self.query_text_edit)

        self.model.connected.connect(self.on_connected)
        self.model.disconnected.connect(self.on_disconnected)

        query_edit = QWidget(self)
        query_edit.setLayout(query_edit_layout)
        query_edit.sizePolicy().setVerticalPolicy(QSizePolicy.Minimum)
        return query_edit

    def build_results_widget(self):
        # Initialize QTabWidget to display table view and log
        # in differnt unclosable tabs
        results_widget = QtWidgets.QTabWidget(self)
        results_widget.setTabsClosable(False)

        # Add table view
        table_view = QtWidgets.QTableView(self)
        table_view.setModel(self.model)
        table_view.sizePolicy().setVerticalPolicy(QSizePolicy.MinimumExpanding)
        results_widget.addTab(table_view, "Data")

        # Att log view
        log = QtWidgets.QTextEdit(self)
        log.setReadOnly(True)
        self.model.executed.connect(log.append)
        results_widget.addTab(log, "Events")
        return results_widget

    def on_query_changed(self):
        """Process query edits by user"""
        if self.is_processing_highlighting:
            # If we caused the invokation of this slot by set highlighted
            # HTML text into query editor, then ignore this call and
            # mark highlighting processing as finished.
            self.is_processing_highlighting = False
        else:
            # If changes to text were made by user, mark beginning of
            # highlighting process
            self.is_processing_highlighting = True
            # Get plain text query and highlight it
            query_text = self.query_text_edit.toPlainText()
            highlighted_query_text = SQLHighlighter.highlight(query_text)

            # After we set highlighted HTML back to QTextEdit form
            # the cursor will jump to the end of the text.
            # To avoid that we remember the current position of the cursor.
            current_cursor = self.query_text_edit.textCursor()
            current_cursor_position = current_cursor.position()
            # Set highlighted text back to editor which will cause the
            # cursor to jump to the end of the text.
            self.query_text_edit_document.setHtml(highlighted_query_text)
            # Return cursor back to the old position
            current_cursor.setPosition(current_cursor_position)
            self.query_text_edit.setTextCursor(current_cursor)
            
    def on_execute_click(self):
        query = self.query_text_edit.toPlainText()
        self.model.execute(query)

    def on_connected(self):
        pass

    def on_disconnected(self):
        pass
    
    # def _setup_layout(self):
    #     self.main_frame = QtWidgets.QVBoxLayout()
    #     self.main_frame.setContentsMargins(0, 0, 0, 0)          
    #     self.setLayout(self.main_frame)
                
    #     self.icon = QtGui.QIcon(":/icons/images/icons/cil-media-play.png")
    #     self.goquery_button = QtWidgets.QPushButton()
    #     self.goquery_button.setFixedHeight(60)
    #     self.goquery_button.setFixedWidth(200)
    #     self.goquery_button.setText("Execute")
    #     self.goquery_button.setIconSize(QtCore.QSize(56,56))
    #     self.goquery_button.setIcon(self.icon)
    #     self.main_frame.addWidget(self.goquery_button)
    #     self.goquery_button.clicked.connect(self.execute)        
                
    #     self.query_edit = QtWidgets.QPlainTextEdit()
    #     self.query_edit.setPlaceholderText("query")
    #     self.query_edit.setFixedHeight(200)
    #     self.main_frame.addWidget(self.query_edit)
        
    #     self.tabs = QtWidgets.QTabWidget()
    #     self.main_frame.addWidget(self.tabs)
        
    #     self.table_result_grid = QtWidgets.QTableWidget()
    #     self.table_result_grid.setRowCount(1000)
    #     self.table_result_grid.setColumnCount(255)
    #     # self.table_result_grid.setFocusPolicy(QtCore.Qt.NoFocus)
    #     self.table_result_grid.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
    #     self.table_result_grid.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
    #     # self.table_result_grid.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
    #     # self.table_result_grid.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    #     # self.table_result_grid.verticalHeader().setVisible(False)
    #     # self.table_result_grid.horizontalHeader().setVisible(False)
    #     self.table_result_grid.setShowGrid(False)        

    #     self.table_result_text = QtWidgets.QPlainTextEdit()
       
    #     self.icontext = QtGui.QIcon(":/icons/images/icons/cil-text.png")
        
    #     self.tabs.addTab(self.table_result_grid, "Result Set")
    #     self.tabs.addTab(self.table_result_text, "Text")
        
    def start(self):
        try:
            self.connect_database()
            self.tab_widget.setCurrentIndex(self.index)
        except:
            pass           

    def close(self):
        pass
    
    def connect_database(self):
        print(self.host_info)
        pass
    
    def execute(self):
        pass

class PostgresqlPlugin(RShellPlugin):
    name = "PostgresqlPlugin"
    
    def __init__(self, main_win):
        super().__init__(main_win)

    def get_tab_cls(self):
        return PostgresTab

    def close(self):
        pass    
