import shutil

from tox import reporter


def ensure_empty_dir(path):
    """TODO: Implement this function"""
    if os.path.exists(path):
        shutil.rmtree(path)
        reporter.verbosity0("Removed directory at {}".format(path))
    os.makedirs(path, exist_ok=True)
    reporter.verbosity0("Created empty directory at {}".format(path))
