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

import csv
import re

from tabulate import tabulate

__TAB_ARGS__ = dict(tablefmt='grid', headers='keys', showindex='always')


def assert_no_blank_line(file):
    with open(file) as infile:
        for line in infile:
            if not line.strip():
                raise AssertionError(f'{file} contains blank lines')


def assert_csv_equal(actual_csv_path, *expected_csv_rows):
    with open(actual_csv_path, encoding='utf-8') as csvfile:
        actual = [list(row.items()) for row in csv.DictReader(csvfile)]

    expected = [list(dict(row).items()) for row in expected_csv_rows]

    def fail(message):
        raise AssertionError(
            f'{message}'
            f'\n\nExpected:\n{tabulate(map(dict, expected), **__TAB_ARGS__)}'
            f'\n\nActual:\n{tabulate(map(dict, actual), **__TAB_ARGS__)}'
        )

    if len(expected) != len(actual):
        fail(f'Expected {len(expected)} rows in CSV file, got {len(actual)}')

    for i, (expected_row, actual_row) in enumerate(zip(expected, actual, strict=True)):
        expected_names, actual_names = [name for name, _ in expected_row], [name for name, _ in actual_row]
        if expected_names != actual_names:
            fail(f'Expected columns {expected_names}, got {actual_names}')

        for (name, expected_value), (_, actual_value) in zip(expected_row, actual_row, strict=True):
            if not re.fullmatch(expected_value, actual_value, re.DOTALL):
                fail(f'CSV file is different from expected (at row {i}, column "{name}")')
