from PyQt5.QtGui import *
import json

protocol_config = [ 
{ 'id': 0, 'name' : 'ssh', 'fields':'host:user:password:port', 'default_port': 22, "plugin": "PuttyTab" }, 
{ 'id': 1, 'name' : 'scp', 'fields':'host:user:password:port', 'default_port': 22, "plugin": "WinSCPTab" },
{ 'id': 2, 'name' : 'vnc', 'fields':'host:port', 'default_port': 22, "plugin": "VncTab" },
{ 'id': 3, 'name' : 'postgresql', 'fields':'host:dbname:user:password:port', 'default_port': 5432, "plugin": "PostgresqlPlugin" },
{ 'id': 4, 'name' : 'oracle', 'fields':'host:user:password:port', 'default_port': 1521, "plugin": "OraclePlugin" },
{ 'id': 5, 'name' : 'sqlite', 'fields':'host', 'default_port': None, "plugin": "SqlitePlugin" },
]

def getprotocols():
    lista = []
    for item in protocol_config:
        lista.append(item['name'])
    return lista

def getprotocolfields(protocol):
    for item in protocol_config:
        if protocol == item['name']:
            return item['fields'].split(':')
    return None

def getprotocolid(protocol):
    for item in protocol_config:
        if protocol == item['name']:
            return item['id']
    return None
        
def getprotocolport(protocol):
    for item in protocol_config:
        if protocol == item['name']:
            return str(item['default_port'])
    return None

def getpluginname(protocol):
    for item in protocol_config:
        if protocol == item['name']:
            return item['plugin']
    return No    
