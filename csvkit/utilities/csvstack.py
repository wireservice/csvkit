#!/usr/bin/env python

import os.path
import sys
from itertools import chain

import agate

from csvkit.cli import CSVKitUtility, isatty, make_default_headers


def _skip_lines(f, args):
    if isinstance(args.skip_lines, int):
        skip_lines = args.skip_lines
        while skip_lines > 0:
            f.readline()
            skip_lines -= 1
    else:
        raise ValueError('skip_lines argument must be an int')

    return skip_lines


class CSVStack(CSVKitUtility):
    description = 'Stack up the rows from multiple CSV files, optionally adding a grouping value.'
    # Override 'f' because the utility accepts multiple files.
    override_flags = ['f', 'L', 'I']

    def add_arguments(self):
        self.argparser.add_argument(
            metavar='FILE', nargs='*', dest='input_paths',
            help='The CSV file(s) to operate on. If omitted, will accept input as piped data via STDIN.')
        self.argparser.add_argument(
            '-g', '--groups', dest='groups',
            help='A comma-separated list of values to add as "grouping factors", one per CSV being stacked. These are '
                 'added to the output as a new column. You may specify a name for the new column using the -n flag.')
        self.argparser.add_argument(
            '-n', '--group-name', dest='group_name',
            help='A name for the grouping column, e.g. "year". Only used when also specifying -g.')
        self.argparser.add_argument(
            '--filenames', dest='group_by_filenames', action='store_true',
            help='Use the filename of each input file as its grouping value. When specified, -g will be ignored.')

        self.argparser.add_argument(
            '--files-from', metavar='FILE',
            help='Read one input path per line from a UTF-8 file or - for standard input.')

    def main(self):
        if self.args.files_from is not None:
            if self.args.input_paths:
                self.argparser.error('--files-from cannot be combined with positional files.')
            if self.args.files_from == '-':
                paths = sys.stdin.read().splitlines()
            else:
                with open(self.args.files_from, encoding='utf-8-sig') as f:
                    paths = f.read().splitlines()

            self.args.input_paths = [path for path in paths if path]
            if not self.args.input_paths:
                self.argparser.error('--files-from did not provide any paths.')
            if '-' in self.args.input_paths:
                self.argparser.error('--files-from requires file paths, not standard input.')
        elif not self.args.input_paths:
            self.args.input_paths = ['-']


        if isatty(sys.stdin) and self.args.input_paths == ['-']:
            sys.stderr.write('No input file or piped data provided. Waiting for standard input:\n')

        has_groups = self.args.groups is not None or self.args.group_by_filenames

        if self.args.groups is not None and not self.args.group_by_filenames:
            groups = self.args.groups.split(',')

            if len(groups) != len(self.args.input_paths):
                self.argparser.error(
                    'The number of grouping values must be equal to the number of CSV files being stacked.')
        else:
            groups = None

        group_name = self.args.group_name if self.args.group_name else 'group'
        use_fieldnames = not self.args.no_header_row

        if use_fieldnames:
            Reader = agate.csv.DictReader
        else:
            Reader = agate.csv.reader

        headers = []
        # Inputs that can't be reopened (standard input and pipes), as (file, reader) after any header row.
        kept = {}

        for i, path in enumerate(self.args.input_paths):
            f = self._open_input_file(path)

            _skip_lines(f, self.args)
            rows = Reader(f, **self.reader_kwargs)

            if use_fieldnames:
                if rows.fieldnames:
                    for field in rows.fieldnames:
                        if field not in headers:
                            headers.append(field)
            else:
                row = next(rows, [])
                headers = list(make_default_headers(len(row)))
                if row:
                    rows = chain([row], rows)

            if path == '-' or not os.path.isfile(path):
                kept[i] = (f, rows)
            else:
                f.close()

            # If we aren't using header rows, we only look at the first file and stack columns in the same order.
            if not use_fieldnames:
                break

        if has_groups:
            headers.insert(0, group_name)

        if use_fieldnames:
            output = agate.csv.DictWriter(self.output_file, fieldnames=headers, **self.writer_kwargs)
            output.writeheader()
        else:
            output = agate.csv.writer(self.output_file, **self.writer_kwargs)
            output.writerow(headers)

        for i, path in enumerate(self.args.input_paths):
            if i in kept:
                f, rows = kept[i]
            else:
                f = self._open_input_file(path)
                _skip_lines(f, self.args)
                rows = Reader(f, **self.reader_kwargs)

            if has_groups:
                if groups:
                    group = groups[i]
                else:
                    group = os.path.basename(f.name)

            for row in rows:
                if has_groups:
                    if use_fieldnames:
                        row[group_name] = group
                    else:
                        row.insert(0, group)

                output.writerow(row)

            f.close()


def launch_new_instance():
    utility = CSVStack()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
