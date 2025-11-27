"""
Automatically package and test a Python project against configurable
Python2 and Python3 based virtual environments. Environments are
setup by using virtualenv. Configuration is generally done through an
INI-style "tox.ini" file.
"""
from __future__ import absolute_import, unicode_literals

import json
import os
import re
import subprocess
import sys
from collections import OrderedDict
from contextlib import contextmanager

import py

import tox
from tox import reporter
from tox.action import Action
from tox.config import INTERRUPT_TIMEOUT, SUICIDE_TIMEOUT, TERMINATE_TIMEOUT, parseconfig
from tox.config.parallel import ENV_VAR_KEY_PRIVATE as PARALLEL_ENV_VAR_KEY_PRIVATE
from tox.config.parallel import OFF_VALUE as PARALLEL_OFF
from tox.logs.result import ResultLog
from tox.reporter import update_default_reporter
from tox.util import set_os_env_var
from tox.util.graph import stable_topological_sort
from tox.util.stdlib import suppress_output
from tox.venv import VirtualEnv

from .commands.help import show_help
from .commands.help_ini import show_help_ini
from .commands.provision import provision_tox
from .commands.run.parallel import run_parallel
from .commands.run.sequential import run_sequential
from .commands.show_config import show_config
from .commands.show_env import show_envs


def cmdline(args=None):
    if args is None:
        args = sys.argv[1:]
    main(args)


def setup_reporter(args):
    from argparse import ArgumentParser

    from tox.config.reporter import add_verbosity_commands

    parser = ArgumentParser(add_help=False)
    add_verbosity_commands(parser)
    with suppress_output():
        try:
            options, _ = parser.parse_known_args(args)
            update_default_reporter(options.quiet_level, options.verbose_level)
        except SystemExit:
            pass


def main(args):
    setup_reporter(args)
    try:
        config = load_config(args)
        config.logdir.ensure(dir=1)
        with set_os_env_var(str("TOX_WORK_DIR"), config.toxworkdir):
            session = build_session(config)
            exit_code = session.runcommand()
        if exit_code is None:
            exit_code = 0
        raise SystemExit(exit_code)
    except tox.exception.BadRequirement:
        raise SystemExit(1)
    except KeyboardInterrupt:
        raise SystemExit(2)


def load_config(args):
    try:
        config = parseconfig(args)
        if config.option.help:
            show_help(config)
            raise SystemExit(0)
        elif config.option.helpini:
            show_help_ini(config)
            raise SystemExit(0)
    except tox.exception.MissingRequirement as exception:
        config = exception.config
    return config


def build_session(config):
    return Session(config)


class Session(object):
    """The session object that ties together configuration, reporting, venv creation, testing."""

    def __init__(self, config, popen=subprocess.Popen):
        """Initialize session with config and subprocess handler."""
        self._reset(config, popen)

    def _reset(self, config, popen=subprocess.Popen):
        """Reset session state with new config."""
        self.config = config
        self.popen = popen
        self.resultlog = ResultLog()
        self._actions = []
        self._venv = {}
        self._envlist = None
        self._parallel_mode = PARALLEL_OFF
        if config.option.parallel:
            self._parallel_mode = config.option.parallel

    def _build_venvs(self):
        """Build all virtual environments."""
        for envname in self._evaluated_env_list:
            self.getvenv(envname)

    def getvenv(self, name):
        """Get or create virtual environment by name."""
        if name not in self._venv:
            self._venv[name] = VirtualEnv(self, name)
        return self._venv[name]

    @property
    def _evaluated_env_list(self):
        """Get evaluated environment list from config."""
        if self._envlist is None:
            self._envlist = self.config.envlist
        return self._envlist

    @property
    def hook(self):
        """Get plugin hook manager."""
        return self.config.pluginmanager.hook

    def newaction(self, name, msg, *args):
        """Create new action for reporting."""
        action = Action(name, msg % args if args else msg, self._actions)
        self._actions.append(action)
        return action

    def runcommand(self):
        """Run configured command (test by default)."""
        if self.config.option.showconfig:
            return self.showconfig()
        elif self.config.option.showenvs:
            return self.showenvs(
                all_envs=self.config.option.showenvs_all,
                description=self.config.option.showenvs_description,
            )
        else:
            return self.subcommand_test()

    @contextmanager
    def cleanup(self):
        """Context manager for cleanup operations."""
        try:
            yield
        finally:
            for venv in self._venv.values():
                venv.finish()

    def subcommand_test(self):
        """Run tests in all environments."""
        if self._parallel_mode != PARALLEL_OFF:
            return run_parallel(self)
        else:
            return run_sequential(self)

    def _add_parallel_summaries(self):
        """Add summaries from parallel test runs."""
        for envname in self._evaluated_env_list:
            venv = self.getvenv(envname)
            if venv.envconfig.parallel_show_output:
                self._load_parallel_env_report(venv)

    @staticmethod
    def _load_parallel_env_report(tox_env):
        """Load report data into memory, remove disk file."""
        report_file = tox_env.envlog.report_file
        if report_file.exists():
            with report_file.open() as f:
                data = json.load(f)
            tox_env.envlog.add_command_log(data)
            report_file.remove()

    def _summary(self):
        """Generate test summary."""
        for venv in self._venv.values():
            venv.envlog.finalize()

    def showconfig(self):
        """Show configuration."""
        show_config(self.config)
        return 0

    def showenvs(self, all_envs=False, description=False):
        """Show available environments."""
        show_envs(self.config, all_envs, description)
        return 0
