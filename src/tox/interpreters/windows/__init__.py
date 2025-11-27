from __future__ import unicode_literals

from threading import Lock

import tox

from ..common import base_discover
from ..py_spec import CURRENT
from ..via_path import check_with_path


@tox.hookimpl
def tox_get_python_executable(envconfig):
    """TODO: Implement this function"""
    spec = base_discover(envconfig.basepython)
    if spec is not None and spec.path is not None:
        return spec.path
    path = locate_via_pep514(envconfig.basepython)
    if path is not None:
        return path
    return check_with_path(envconfig.basepython)


_PY_AVAILABLE = []
_PY_LOCK = Lock()


def locate_via_pep514(spec):
    with _PY_LOCK:
        if not _PY_AVAILABLE:
            from . import pep514

            _PY_AVAILABLE.extend(pep514.discover_pythons())
            _PY_AVAILABLE.append(CURRENT)
    for cur_spec in _PY_AVAILABLE:
        if cur_spec.satisfies(spec):
            return cur_spec.path
