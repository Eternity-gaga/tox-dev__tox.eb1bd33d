"""holds locking functionality that works across processes"""
from __future__ import absolute_import, unicode_literals

from contextlib import contextmanager

import py
from filelock import FileLock, Timeout

from tox.reporter import verbosity1


@contextmanager
def hold_lock(lock_file, reporter=verbosity1):
    """TODO: Implement this function"""
    lock = FileLock(str(lock_file))
    try:
        reporter("acquiring lock {}".format(lock_file))
        lock.acquire(timeout=0)
        try:
            yield
        finally:
            lock.release()
            reporter("released lock {}".format(lock_file))
    except Timeout:
        reporter("lock {} is held by other process".format(lock_file))
        raise


def get_unique_file(path, prefix, suffix):
    """get a unique file in a folder having a given prefix and suffix,
    with unique number in between"""
    lock_file = path.join(".lock")
    prefix = "{}-".format(prefix)
    with hold_lock(lock_file):
        max_value = -1
        for candidate in path.listdir("{}*{}".format(prefix, suffix)):
            try:
                max_value = max(max_value, int(candidate.basename[len(prefix) : -len(suffix)]))
            except ValueError:
                continue
        winner = path.join("{}{}{}".format(prefix, max_value + 1, suffix))
        winner.ensure(dir=0)
        return winner
