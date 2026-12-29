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
import math
import os

import pytest

from .column import *

# Columns that are omitted when tests are only collected.
RESULT_COLUMNS = {STATUS, SUCCESS, MESSAGE, DURATION, DURATION_FORMATTED, PROPERTIES, PROPERTIES_AS_COLUMNS, WORKER}


class CSVReporter:
    def __init__(self, csv_path, columns, delimiter, quote_char, append=False):
        self._csv_path = csv_path
        self._columns = columns
        self._delimiter = delimiter
        self._quote_char = quote_char
        self._append = append
        self._rows = []
        self._written = False
        self._indexes = {}

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        outcome = yield
        report = outcome.get_result()

        if report.when != 'call' and report.passed:
            return

        if not self._indexes:
            self._indexes = {item: index for index, item in enumerate(item.session.items)}
        report._csv_index = self._indexes.get(item, math.inf)
        report._csv_outcome = report.outcome
        report._csv_rows = {
            column_id: dict(column(item, report)) if callable(column) else {column_id: str(column)}
            for column_id, column in self._columns.items()
        }

    # After the terminal reporter, which changes the outcome of the tests containing failed subtests.
    @pytest.hookimpl(trylast=True)
    def pytest_runtest_logreport(self, report):
        rows = getattr(report, '_csv_rows', None)
        if rows is not None:
            if report.outcome != report._csv_outcome:
                for column_id in (STATUS, SUCCESS, MESSAGE):
                    # These builtin columns do not use the item, which is not available with pytest-xdist.
                    if self._columns.get(column_id) is BUILTIN_COLUMNS_REGISTRY[column_id]:
                        rows[column_id] = dict(self._columns[column_id](None, report))
            self._rows.append((report._csv_index, rows))
        elif report.when == '???':
            # A worker crashed, and xdist called logreport with a fake report. The item is not available.
            self._rows.append((math.inf, self._make_partial_row(None, report)))

    def pytest_collection_finish(self, session):
        if session.config.option.collectonly:
            self._rows = [(index, self._make_partial_row(item, None)) for index, item in enumerate(session.items)]

    def _make_partial_row(self, item, report):
        row = {}
        for column_id, column in self._columns.items():
            if not callable(column):
                row[column_id] = {column_id: str(column)}
            elif report is None and column_id in RESULT_COLUMNS:
                row[column_id] = {}
            else:
                try:
                    row[column_id] = dict(column(item, report))
                except Exception:
                    # Custom columns may not support a missing item or report.
                    row[column_id] = {}
        return row

    def pytest_sessionfinish(self, session):
        if not self._rows or hasattr(session.config, 'workerinput'):
            return

        directory = os.path.dirname(self._csv_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        # With pytest-xdist, tests are reported in the order they finish.
        rows = [row for _, row in sorted(self._rows, key=lambda row: row[0])]

        headers = {
            column_id: list(sorted(set(header for row in rows for header in row[column_id])))
            for column_id in self._columns
        }

        header = [name for column_id in self._columns for name in headers[column_id]]
        with open(self._csv_path, 'a+' if self._append else 'w', newline='', encoding='utf-8') as out:
            writer = csv.writer(out, delimiter=self._delimiter, quotechar=self._quote_char, quoting=csv.QUOTE_MINIMAL)

            if self._append and out.tell():
                self._prepare_append(out, header)
            else:
                writer.writerow(header)

            for row in rows:
                writer.writerow(
                    [row[column_id].get(header, '') for column_id in self._columns for header in headers[column_id]]
                )

        self._written = True
        session.config.hook.pytest_csv_written(csv_path=self._csv_path)

    def _prepare_append(self, out, header):
        out.seek(0)
        try:
            existing = next(csv.reader(out, delimiter=self._delimiter, quotechar=self._quote_char, strict=True))
        except (csv.Error, UnicodeDecodeError) as error:
            raise pytest.UsageError(f'cannot append to {self._csv_path}: invalid CSV header') from error
        # Custom columns can use non-string keys. Compare them as csv.writer writes them.
        expected = ['' if name is None else str(name) for name in header]
        if existing != expected:
            raise pytest.UsageError(f'cannot append to {self._csv_path}: CSV header does not match selected columns')

        # Check the last byte without reading the whole report or seeking into a UTF-8 character.
        out.buffer.seek(-1, os.SEEK_END)
        last = out.buffer.read(1)
        out.seek(0, os.SEEK_END)
        if last not in (b'\r', b'\n'):
            out.write('\r\n')

    def pytest_terminal_summary(self, terminalreporter):
        if self._written:
            terminalreporter.write_sep('-', f'CSV report: {self._csv_path}')
