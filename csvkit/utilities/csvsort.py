#!/usr/bin/env python

import re
from functools import cmp_to_key

import agate

from csvkit.cli import CSVKitUtility, parse_column_identifiers
from csvkit.exceptions import ColumnIdentifierError


def ignore_case_sort(key):

    def inner(row):
        return tuple(
            agate.NullOrder() if row[n] is None else (row[n].upper() if isinstance(row[n], str) else row[n])
            for n in key
        )

    return inner


def parse_sort_columns(ids, column_names, column_offset=1):
    """
    Parse the ``-c/--columns`` argument into a list of ``(index, descending)`` pairs.

    A column identifier prefixed with ``~`` (e.g. ``~3`` or ``~total``) sorts that
    column in descending order. Ranges (e.g. ``3-5``) sort ascending, and a range
    cannot be prefixed with ``~``; list each descending column individually.
    """
    if not ids:
        return [(index, False) for index in range(len(column_names))]

    columns = []
    for identifier in ids.split(','):
        if identifier.startswith('~') and identifier not in column_names:
            name = identifier[1:]
            if name not in column_names and re.fullmatch(r'\d*[-:]\d*', name):
                raise ColumnIdentifierError(
                    "Column '%s' is invalid. A range cannot be prefixed with '~'. "
                    "List each descending column individually, e.g. '~3,~4,~5'." % identifier
                )
            indices = parse_column_identifiers(name, column_names, column_offset)
            columns.extend((index, True) for index in indices)
        else:
            indices = parse_column_identifiers(identifier, column_names, column_offset)
            columns.extend((index, False) for index in indices)

    return columns


def mixed_direction_sort(columns, ignore_case=False):
    """
    Return a ``functools.cmp_to_key`` key function that sorts rows by the given
    ``(index, descending)`` columns. Null values sort last in an ascending
    column and first in a descending column.
    """

    def compare(row_a, row_b):
        for index, descending in columns:
            value_a = row_a[index]
            value_b = row_b[index]

            if ignore_case:
                if isinstance(value_a, str):
                    value_a = value_a.upper()
                if isinstance(value_b, str):
                    value_b = value_b.upper()

            if value_a is None and value_b is None:
                result = 0
            elif value_a is None:
                result = 1
            elif value_b is None:
                result = -1
            else:
                result = (value_a > value_b) - (value_a < value_b)

            if result:
                return -result if descending else result

        return 0

    return cmp_to_key(compare)


class CSVSort(CSVKitUtility):
    description = 'Sort CSV files. Like the Unix "sort" command, but for tabular data.'

    def add_arguments(self):
        self.argparser.add_argument(
            '-n', '--names', dest='names_only', action='store_true',
            help='Display column names and indices from the input CSV and exit.')
        self.argparser.add_argument(
            '-c', '--columns', dest='columns',
            help='A comma-separated list of column indices, names or ranges to sort by, e.g. "1,id,3-5". '
                 'Prefix a column with "~" to sort it in descending order, e.g. "1,id,~3". '
                 'Defaults to all columns.')
        self.argparser.add_argument(
            '-r', '--reverse', dest='reverse', action='store_true',
            help='Sort in descending order.')
        self.argparser.add_argument(
            '-i', '--ignore-case', dest='ignore_case', action='store_true',
            help='Perform case-independent sorting.')
        self.argparser.add_argument(
            '-y', '--snifflimit', dest='sniff_limit', type=int, default=1024,
            help='Limit CSV dialect sniffing to the specified number of bytes. '
                 'Specify "0" to disable sniffing entirely, or "-1" to sniff the entire file.')
        self.argparser.add_argument(
            '-I', '--no-inference', dest='no_inference', action='store_true',
            help='Disable type inference (and --locale, --date-format, --datetime-format, --no-leading-zeroes) '
                 'when parsing the input.')

    def main(self):
        if self.args.names_only:
            self.print_column_names()
            return

        if self.additional_input_expected():
            self.argparser.error('You must provide an input file or piped data.')

        sniff_limit = self.args.sniff_limit if self.args.sniff_limit != -1 else None
        table = agate.Table.from_csv(
            self.input_file,
            skip_lines=self.args.skip_lines,
            sniff_limit=sniff_limit,
            column_types=self.get_column_types(),
            **self.reader_kwargs,
        )

        columns = parse_sort_columns(
            self.args.columns,
            table.column_names,
            self.get_column_offset(),
        )

        if any(descending for _, descending in columns):
            key = mixed_direction_sort(columns, ignore_case=self.args.ignore_case)
        else:
            key = [index for index, _ in columns]
            if self.args.ignore_case:
                key = ignore_case_sort(key)

        table = table.order_by(key, reverse=self.args.reverse)
        table.to_csv(self.output_file, **self.writer_kwargs)


def launch_new_instance():
    utility = CSVSort()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
