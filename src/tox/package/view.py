import os
from itertools import chain

import six

from tox.reporter import verbosity1


def create_session_view(package, temp_dir):
    """once we build a package we cannot return that directly, as a subsequent call
    might delete that package (in order to do its own build); therefore we need to
    return a view of the file that it's not prone to deletion and can be removed when the
    session ends
    """
    import shutil
    package_name = os.path.basename(package)
    dest_path = os.path.join(temp_dir, package_name)
    shutil.copy2(package, dest_path)
    return dest_path
