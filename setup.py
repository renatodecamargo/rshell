import sys
import os
from cx_Freeze import setup, Executable

# ADD FILES
files = ['icon.ico','style.qss','resources/','sessions/']
packages = [ "psycopg2", "PyQt5", "pygments", "sqlite3" ]
excludes = [ ]

# TARGET
target = Executable(
    script="rshell.py",
    base="Win32GUI",
    icon="icon.ico"
)

# SETUP CX FREEZE
setup(
    name = "rshell",
    version = "1.0",
    description = "Lean Developer",
    author = "Renato de Camargo",
    options = {'build_exe' : {'include_files' : files, 'packages' : packages, "excludes": excludes }},
    executables = [target]
)
