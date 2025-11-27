from __future__ import absolute_import, unicode_literals


class CommandLog(object):
    """Report commands interacting with third party tools"""

    def __init__(self, env_log, list=None):
        """Initialize the command log with environment log and command list"""
        self.env_log = env_log
        self.commands = list if list is not None else []

    def add_command(self, argv, output, retcode):
        """Add a command execution to the log with its arguments, output and return code"""
        self.commands.append({
            'argv': argv,
            'output': output,
            'retcode': retcode
        })
