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


@pytest.mark.skipif(pytest.version_tuple < (9,), reason='subtests are not available')
@pytest.mark.parametrize('args', [[], ['-n', '2']], ids=['no-xdist', 'xdist'])
def test_failed_subtest(pytester, args):
    pytester.makepyfile("""
        def test_01(subtests):
            for i in range(2):
                with subtests.test(i=i):
                    assert i == 0
    """)
    pytester.runpytest('--csv', 'tests.csv', '--csv-columns', 'name,status,success,message', *args)
    assert_csv_equal(
        'tests.csv',
        [(NAME, 'test_01'), (STATUS, PASSED), (SUCCESS, 'True'), (MESSAGE, '')],
        [(NAME, 'test_01'), (STATUS, FAILED), (SUCCESS, 'False'), (MESSAGE, 'assert 1 == 0')],
        [(NAME, 'test_01'), (STATUS, FAILED), (SUCCESS, 'False'), (MESSAGE, 'contains 1 failed subtest')],
    )
