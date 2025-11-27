from __future__ import absolute_import, unicode_literals


def add_verbosity_commands(parser):
    """Add common verbosity options to an argument parser"""
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '-v', '--verbose',
        action='count',
        default=0,
        help='Increase verbosity (can be specified multiple times)'
    )
    group.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress output'
    )
    parser.add_argument(
        '--verbosity',
        type=int,
        choices=[0, 1, 2, 3],
        help='Set verbosity level explicitly (0-3)'
    )
