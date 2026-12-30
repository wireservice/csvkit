#!/usr/bin/env python
import itertools
import sys

import agate

from csvkit.cli import CSVKitUtility, make_default_headers


class CSVSlice(CSVKitUtility):
    description = 'Select a range of rows from a CSV file, preserving the header row.'
    override_flags = ['L', 'I']

    def add_arguments(self):
        self.argparser.add_argument(
            '-s', '--start-row', type=int, default=0,
            help='The first data row to output, starting at 0. Defaults to the first row.')
        self.argparser.add_argument(
            '-n', '--num-rows', type=int,
            help='The maximum number of data rows to output. Defaults to all remaining rows.')

    def main(self):
        if self.args.start_row < 0:
            self.argparser.error('--start-row must be at least 0.')
        if self.args.num_rows is not None and self.args.num_rows < 0:
            self.argparser.error('--num-rows must be at least 0.')

        if self.additional_input_expected():
            sys.stderr.write('No input file or piped data provided. Waiting for standard input:\n')

        rows = agate.csv.reader(self.skip_lines(), **self.reader_kwargs)
        first_row = next(rows, None)
        if first_row is None:
            return

        if self.args.no_header_row:
            column_names = make_default_headers(len(first_row))
            rows = itertools.chain([first_row], rows)
        else:
            column_names = first_row

        writer = agate.csv.writer(self.output_file, **self.writer_kwargs)
        writer.writerow(column_names)

        if self.args.num_rows == 0:
            return

        start = self.args.start_row
        stop = start + self.args.num_rows if self.args.num_rows is not None else None
        writer.writerows(itertools.islice(rows, start, stop))


def launch_new_instance():
    utility = CSVSlice()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
