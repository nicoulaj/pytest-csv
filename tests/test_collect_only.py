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

import pytest

from pytest_csv.column import *

from ._utils import assert_csv_equal


@pytest.mark.parametrize('args', [[], ['-n', '2']], ids=['no-xdist', 'xdist'])
def test_collect_only(pytester, args):
    pytester.makeconftest("""
        def pytest_csv_register_columns(columns):
            columns['constant'] = 'foo'
            columns['item'] = lambda item, report: {'item': item.name}
            columns['report'] = lambda item, report: {'report': report.nodeid}
    """)
    pytester.makepyfile("""
        import pytest

        @pytest.mark.parametrize('i', range(2))
        def test_01(i):
            raise Exception
    """)
    pytester.runpytest('--collect-only', '--csv', 'tests.csv', '--csv-add-columns', 'constant,item,report', *args)
    assert_csv_equal(
        'tests.csv',
        *(
            [
                (ID, rf'test_collect_only.py::test_01\[{i}\]'),
                (MODULE, 'test_collect_only'),
                (NAME, rf'test_01\[{i}\]'),
                (FILE, 'test_collect_only.py'),
                (DOC, ''),
                (MARKERS, 'parametrize'),
                ('constant', 'foo'),
                ('item', rf'test_01\[{i}\]'),
            ]
            for i in range(2)
        ),
    )
