import os
import re

import packaging.version
import py

import tox
from tox import reporter
from tox.exception import MissingDependency

_SPEC_2_PACKAGE = {}


def resolve_package(package_spec):
    global _SPEC_2_PACKAGE
    try:
        return _SPEC_2_PACKAGE[package_spec]
    except KeyError:
        _SPEC_2_PACKAGE[package_spec] = x = get_latest_version_of_package(package_spec)
        return x


def get_latest_version_of_package(package_spec):
    """Return the filename of the latest version of a package matching the spec.
    
    Args:
        package_spec: The package name specification to match (e.g., "package_name")
    
    Returns:
        str: The filename of the package with the highest version number
    
    Raises:
        MissingDependency: If no matching package is found
    """
    package_files = []
    for filename in os.listdir('.'):
        if filename.startswith(package_spec + '-'):
            version = get_version_from_filename(filename)
            if version is not None:
                package_files.append((version, filename))
    
    if not package_files:
        raise MissingDependency(package_spec)
    
    # Sort by version and return the filename with highest version
    package_files.sort(key=lambda x: x[0])
    return package_files[-1][1]


_REGEX_FILE_NAME_WITH_VERSION = re.compile(r"[\w_+.-]+-(.*)\.(zip|tar\.gz)")


def get_version_from_filename(basename):
    m = _REGEX_FILE_NAME_WITH_VERSION.match(basename)
    if m is None:
        return None
    version = m.group(1)
    try:
        return packaging.version.Version(version)
    except packaging.version.InvalidVersion:
        return None
