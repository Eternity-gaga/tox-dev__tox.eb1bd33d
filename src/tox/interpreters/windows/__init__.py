from __future__ import unicode_literals

from threading import Lock

import tox

from ..common import base_discover
from ..py_spec import CURRENT
from ..via_path import check_with_path


@tox.hookimpl
def tox_get_python_executable(envconfig):
    spec, path = base_discover(envconfig)
    if path is not None:
        return path

    # third check if the literal base python is on PATH
    candidates = [envconfig.basepython]
    # or check known locations
    if spec.major is not None and spec.minor is not None:
        pass
    return check_with_path(candidates, spec)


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
