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

from pytest_csv.column import *

from ._utils import assert_csv_equal

COLUMNS = 'id,module,class,function,name,file,doc,markers,parameters,status'


def test_doctest(pytester):
    pytester.makefile('.txt', doc='>>> 1 + 1\n2')
    result = pytester.runpytest('--doctest-glob=*.txt', '--csv', 'tests.csv', '--csv-columns', COLUMNS)
    result.assert_outcomes(passed=1)
    assert_csv_equal(
        'tests.csv',
        [
            (ID, 'doc.txt::doc.txt'),
            (MODULE, 'doc'),
            (CLASS, ''),
            (FUNCTION, 'doc.txt'),
            (NAME, 'doc.txt'),
            (FILE, 'doc.txt'),
            (DOC, ''),
            (MARKERS, ''),
            (PARAMETERS, ''),
            (STATUS, PASSED),
        ],
    )


def test_custom_item(pytester):
    pytester.makeconftest("""
        import pytest

        class MyItem(pytest.Item):
            def runtest(self):
                pass

        class MyFile(pytest.File):
            def collect(self):
                yield MyItem.from_parent(self, name='item 1')

        def pytest_collect_file(parent, file_path):
            if file_path.suffix == '.yml':
                return MyFile.from_parent(parent, path=file_path)
    """)
    pytester.mkdir('dir')
    pytester.makefile('.yml', **{'dir/test': ''})
    result = pytester.runpytest('--csv', 'tests.csv', '--csv-columns', 'id,module,name,status')
    result.assert_outcomes(passed=1)
    assert_csv_equal(
        'tests.csv',
        [(ID, 'dir/test.yml::item 1'), (MODULE, 'dir.test'), (NAME, 'item 1'), (STATUS, PASSED)],
    )
