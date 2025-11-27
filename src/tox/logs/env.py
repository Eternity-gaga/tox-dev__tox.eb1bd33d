from __future__ import absolute_import, unicode_literals

from tox.interpreters.via_path import get_python_info

from .command import CommandLog


class EnvLog(object):
    """Report the status of a tox environment"""

    def __init__(self, result_log, name, dict):
        """Initialize the environment log with result log, name and dictionary"""
        self.result_log = result_log
        self.name = name
        self.dict = dict
        self.python_info = None
        self.installed_packages = None
        self.installpkg = None
        self.command_logs = {}

    def set_python_info(self, python_executable):
        """Set python interpreter information"""
        self.python_info = get_python_info(python_executable)

    def get_commandlog(self, name):
        """get the command log for a given group name"""
        if name not in self.command_logs:
            self.command_logs[name] = CommandLog()
        return self.command_logs[name]

    def set_installed(self, packages):
        """Set the list of installed packages"""
        self.installed_packages = packages

    def set_header(self, installpkg):
        """
        :param py.path.local installpkg: Path to the package.
        """
        self.installpkg = installpkg
