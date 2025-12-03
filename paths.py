import sys, os
""" AI Generated Function """
def resource_path(relative_path):
    """ Get absolute path to resource, works for PyInstaller and dev """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)