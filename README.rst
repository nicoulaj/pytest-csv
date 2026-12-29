pytest-csv
==========

.. image:: https://img.shields.io/pypi/v/pytest-csv.svg
   :target: https://pypi.org/project/pytest-csv
   :alt: last release

.. image:: https://img.shields.io/pypi/pyversions/pytest-csv.svg
   :target: https://pypi.org/project/pytest-csv
   :alt: pypi package

.. image:: https://img.shields.io/badge/pytest-8%2B-green.svg
   :target: https://pytest.org
   :alt: pytest supported versions

.. image:: https://github.com/nicoulaj/pytest-csv/actions/workflows/build.yml/badge.svg
   :target: https://github.com/nicoulaj/pytest-csv/actions
   :alt: continuous integration

----

**CSV output for pytest.**

----

Installation
------------

Install using pip:
::

  pip install pytest-csv

It requires Python 3.11 and pytest 8 or later.

Usage
-----

* To enable the CSV report:

  ::

    pytest --csv tests.csv

* To collect results from successive runs in one report:

  ::

    pytest tests/unit --csv tests.csv
    pytest tests/integration --csv tests.csv --csv-append

  By default, each run replaces the report. With ``--csv-append``, the first run writes the header if the file is
  missing or empty. Later runs add rows only if the header matches, including column order. Use the same delimiter,
  quote character and columns for each run. Columns derived from parameters or properties can vary between runs.

* To customize the CSV delimiter/quoting characters:

  ::

    pytest --csv tests.csv --csv-delimiter ';' --csv-quote-char '"'

* To customize the columns:

  ::

    pytest --csv tests.csv --csv-columns host,function,status,duration,parameters_as_columns

  Put test files before this option: ``pytest test_foo.py --csv tests.csv --csv-columns id,status``.

* To add columns to the default ones:

  ::

    pytest --csv tests.csv --csv-add-columns host,worker

* This is the reference of all available columns:

  +----------------------------+--------------------------------------------------------------------------+
  | Column                     | Description                                                              |
  +============================+==========================================================================+
  | ``id``                     | pytest test identifier                                                   |
  +----------------------------+--------------------------------------------------------------------------+
  | ``module``                 | test module name                                                         |
  +----------------------------+--------------------------------------------------------------------------+
  | ``class``                  | test class                                                               |
  +----------------------------+--------------------------------------------------------------------------+
  | ``function``               | test function name                                                       |
  +----------------------------+--------------------------------------------------------------------------+
  | ``name``                   | test name, with arguments                                                |
  +----------------------------+--------------------------------------------------------------------------+
  | ``file``                   | test module file                                                         |
  +----------------------------+--------------------------------------------------------------------------+
  | ``doc``                    | test function docstring                                                  |
  +----------------------------+--------------------------------------------------------------------------+
  | ``status``                 | test status (passed, failed, error, skipped, xpassed or xfailed)         |
  +----------------------------+--------------------------------------------------------------------------+
  | ``success``                | test status, as a boolean                                                |
  +----------------------------+--------------------------------------------------------------------------+
  | ``duration``               | test duration, in seconds                                                |
  +----------------------------+--------------------------------------------------------------------------+
  | ``duration_formatted``     | test duration, human readable                                            |
  +----------------------------+--------------------------------------------------------------------------+
  | ``message``                | error message, if any                                                    |
  +----------------------------+--------------------------------------------------------------------------+
  | ``markers``                | test markers, as a comma-separated list                                  |
  +----------------------------+--------------------------------------------------------------------------+
  | ``markers_with_args``      | test markers with their arguments, as a comma-separated list             |
  +----------------------------+--------------------------------------------------------------------------+
  | ``markers_as_columns``     | test markers, each as a separate column                                  |
  +----------------------------+--------------------------------------------------------------------------+
  | ``markers_args_as_columns``| test markers with their arguments, each as a separate column             |
  +----------------------------+--------------------------------------------------------------------------+
  | ``parameters``             | test parameters, as a comma-separated list                               |
  +----------------------------+--------------------------------------------------------------------------+
  | ``parameters_as_columns``  | test parameters, each as a separate column                               |
  +----------------------------+--------------------------------------------------------------------------+
  | ``properties``             | properties recorded using ``record_property``, as a comma-separated list |
  +----------------------------+--------------------------------------------------------------------------+
  | ``properties_as_columns``  | properties recorded using ``record_property``, each as a separate column |
  +----------------------------+--------------------------------------------------------------------------+
  | ``user``                   | current user name                                                        |
  +----------------------------+--------------------------------------------------------------------------+
  | ``host``                   | current host (from ``platform`` module)                                  |
  +----------------------------+--------------------------------------------------------------------------+
  | ``system``                 | current system name (from ``platform`` module)                           |
  +----------------------------+--------------------------------------------------------------------------+
  | ``system_release``         | current system release info (from ``platform`` module)                   |
  +----------------------------+--------------------------------------------------------------------------+
  | ``system_version``         | current system version info (from ``platform`` module)                   |
  +----------------------------+--------------------------------------------------------------------------+
  | ``python_implementation``  | current python implementation (from ``platform`` module)                 |
  +----------------------------+--------------------------------------------------------------------------+
  | ``python_version``         | current python version (from ``platform`` module)                        |
  +----------------------------+--------------------------------------------------------------------------+
  | ``working_directory``      | current working directory                                                |
  +----------------------------+--------------------------------------------------------------------------+
  | ``worker``                 | pytest-xdist worker (``gw0``, ``gw1``...), if any                        |
  +----------------------------+--------------------------------------------------------------------------+

* To write the list of tests without running them (columns that depend on the result are omitted):

  ::

    pytest --collect-only --csv tests.csv

* To add some data directly from a test function, enable `properties_as_columns` and use:

  ::

    def test_01(record_property):
        record_property('my column 1', 42)
        record_property('my column 2', 'foo bar')

* To define new column types, in ``conftest.py`` (`more examples here <https://github.com/nicoulaj/pytest-csv/blob/master/pytest_csv/_hooks.py#L20>`_):

  ::

    def pytest_csv_register_columns(columns):
        columns['my_simple_column'] = lambda item, report: {'my column': report.nodeid}

Contributing
------------

Contributions are welcome, please see `CONTRIBUTING <https://github.com/nicoulaj/pytest-csv/blob/master/CONTRIBUTING.md>`_.
Please report issues `here <https://github.com/nicoulaj/pytest-csv/issues>`_.

License
-------

This software is released under the GNU General Public License v3.0, see ``COPYING`` for details.
