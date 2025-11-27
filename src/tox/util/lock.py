"""holds locking functionality that works across processes"""
from __future__ import absolute_import, unicode_literals

from contextlib import contextmanager

import py
from filelock import FileLock, Timeout

from tox.reporter import verbosity1


@contextmanager
def hold_lock(lock_file, reporter=verbosity1):
    py.path.local(lock_file.dirname).ensure(dir=1)
    lock = FileLock(str(lock_file))
    try:
        try:
            lock.acquire(0.0001)
        except Timeout:
            reporter("lock file {} present, will block until released".format(lock_file))
            lock.acquire()
        yield
    finally:
        lock.release(force=True)


def get_unique_file(path, prefix, suffix):
    """get a unique file in a folder having a given prefix and suffix,
    with unique number in between"""
    folder = py.path.local(path)
    folder.ensure(dir=1)  # ensure directory exists
    num = 1
    while True:
        filename = "{}{}{}".format(prefix, num, suffix)
        file_path = folder.join(filename)
        if not file_path.exists():
            return file_path
        num += 1
