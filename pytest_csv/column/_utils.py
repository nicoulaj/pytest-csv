# ----------------------------------------------------------------------
# pytest-csv - https://github.com/nicoulaj/pytest-csv
# copyright (c) 2018-2021 pytest-csv contributors
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
# ----------------------------------------------------------------------

import getpass
import os
import re
from itertools import chain

__NODE_ID__ = re.compile(
    r'(?P<module>.+)\.py(?:::(?P<class>[^:]+)(?:::.+)?)?::(?P<function>[^\[]+)(?:\[(?P<params>.*)\])?'
)


def parse_node_id(node_id):
    match = re.search(__NODE_ID__, node_id)
    if match:
        return (
            match.group('module').replace('/', '.'),
            match.group('class') or '',
            match.group('function'),
            match.group('params') or '',
        )
    # Not a Python test, for example a doctest in a text file.
    file, _, name = node_id.partition('::')
    return os.path.splitext(file)[0].replace('/', '.'), '', name, ''


def get_user():
    try:
        return getpass.getuser()
    except Exception:
        # The user can be unknown, for example in containers.
        return os.path.basename(os.path.expanduser('~'))


def get_test_doc(item):
    obj = getattr(item, 'obj', None)
    # Doctests in text files have no object.
    return '' if obj is None else obj.__doc__ or ''


def get_test_args(item):
    return item.callspec.params if hasattr(item, 'callspec') else {}


def get_test_markers(item):
    return list(item.iter_markers())


def format_mark_info(mark, with_args=True):
    if not with_args or (not mark.args and not mark.kwargs):
        return mark.name
    return f'{mark.name}({format_mark_info_args(mark)})'


def format_mark_info_args(mark):
    return ','.join(chain((str(arg) for arg in mark.args), (f'{k}={v}' for k, v in sorted(mark.kwargs.items()))))
