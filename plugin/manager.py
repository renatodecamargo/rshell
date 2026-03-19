from plugin.session_manager import SessionManagerPlugin
from plugin.tab_manager import TabManagerPlugin
from plugin.quick_connect import QuickConnectPlugin
from plugin.putty_tab import PuttyTabPlugin
from plugin.upload import UploadPlugin
from plugin.setting_and_other import SettingPlugin
from plugin.vnc_tab import VncTabPlugin
from plugin.winscp import WinScpPlugin
from plugin.oracle import OraclePlugin
from plugin.postgres import PostgresqlPlugin
from plugin.sqlite import SqlitePlugin

enable_plugins = [
    SessionManagerPlugin,
    QuickConnectPlugin,
    TabManagerPlugin,
    PuttyTabPlugin,
    #UploadPlugin,
    #VncTabPlugin,
    #WinScpPlugin,
    #SettingPlugin,
    OraclePlugin,
    PostgresqlPlugin,
    SqlitePlugin
]
