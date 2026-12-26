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


def test_custom_columns_01(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-columns', 'module,name,status')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (MODULE, r'.*test_custom_columns_01'),
            (NAME, 'test_01'),
            (STATUS, PASSED),
        ],
    )


def test_custom_columns_02(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-columns', 'module', 'name', 'status')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (MODULE, r'.*test_custom_columns_02'),
            (NAME, 'test_01'),
            (STATUS, PASSED),
        ],
    )


def test_custom_columns_03(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-columns', 'module,name', 'status')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (MODULE, r'.*test_custom_columns_03'),
            (NAME, 'test_01'),
            (STATUS, PASSED),
        ],
    )


def test_custom_columns_04(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-columns', ' module  , name', ' status')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (MODULE, r'.*test_custom_columns_04'),
            (NAME, 'test_01'),
            (STATUS, PASSED),
        ],
    )


def test_add_columns_01(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-add-columns', 'host,user')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (ID, '.*test_add_columns_01.py::test_01'),
            (MODULE, r'.*test_add_columns_01'),
            (NAME, 'test_01'),
            (FILE, r'.*test_add_columns_01.py'),
            (DOC, ''),
            (MARKERS, ''),
            (STATUS, PASSED),
            (MESSAGE, ''),
            (DURATION, r'.*'),
            (HOST, '.+'),
            (USER, '.+'),
        ],
    )


def test_custom_delimiter(testdir):
    testdir.makepyfile("""
        def test_01():
            pass
    """)

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-delimiter', '|')

    result.assert_outcomes(passed=1)

    with open('tests.csv') as csv:
        text = csv.read()
        assert ',' not in text
        assert '|' in text


def test_custom_quote_char(testdir):
    testdir.makepyfile('''
        def test_01():
            """
            This is a test.
            This is a test.
            This is a test.
            """
            pass
    ''')

    result = testdir.runpytest('--csv', 'tests.csv', '--csv-quote-char', "'")

    result.assert_outcomes(passed=1)

    with open('tests.csv') as csv:
        text = csv.read()
        assert "'This is a test" in text


def test_named_test(testdir):
    testdir.makepyfile(
        mytest="""
        def test_01():
            pass
    """
    )

    result = testdir.runpytest('mytest.py::test_01', '--csv', 'tests.csv', '--csv-columns', 'module,name,status')

    result.assert_outcomes(passed=1)

    assert_csv_equal(
        'tests.csv',
        [
            (MODULE, r'.*mytest'),
            (NAME, 'test_01'),
            (STATUS, PASSED),
        ],
    )


@pytest.mark.parametrize('option', ['--csv-columns', '--csv-add-columns'])
@pytest.mark.parametrize('value', ['id,does-not-exist', 'does-not-exist'])
def test_unknown_column(pytester, option, value):
    result = pytester.runpytest('--csv', 'tests.csv', option, value)

    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(['ERROR: unknown CSV column "does-not-exist"', '*available columns: *duration, *'])


def test_unknown_column_test_file(pytester):
    test_file = pytester.makepyfile('def test_01(): pass')

    result = pytester.runpytest('--csv', 'tests.csv', '--csv-columns', 'id', test_file.name)

    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines([f'ERROR: unknown CSV column "{test_file.name}"', '*test files must be before*'])


def test_report_path_is_printed(pytester):
    pytester.makepyfile('def test_01(): pass')
    pytester.runpytest('--csv', 'tests.csv').stdout.fnmatch_lines(['*CSV report: tests.csv*'])


def test_report_path_is_not_printed_without_tests(pytester):
    result = pytester.runpytest('--csv', 'tests.csv')
    assert not (pytester.path / 'tests.csv').exists()
    result.stdout.no_fnmatch_line('*CSV report*')
