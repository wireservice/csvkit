"""
CSV output that keeps a CRLF inside a quoted field intact.

``agate.csv.Writer`` replaces every carriage return in a value with a line feed, so that a
field containing one is quoted by the :mod:`csv` module instead of breaking the record.
That rule also catches the CRLF of a quoted multi-line field, which turns it into two line
breaks. Only a carriage return that is not already part of a CRLF needs converting.
"""

import re

import agate

BARE_CR = re.compile(r'\r(?!\n)')


class Writer(agate.csv.Writer):
    def writerow(self, row):
        if self.line_numbers:
            row = list(row)
            self._append_line_number(row)

        self.writer.writerow([BARE_CR.sub('\n', value) if isinstance(value, str) else value for value in row])


def writer(f, **kwargs):
    """
    Return a CSV writer for the file object `f`.
    """
    return Writer(f, **kwargs)


def write_table(table, f, **kwargs):
    """
    Write `table` to the file object `f`, like `agate.Table.to_csv`, but keeping a CRLF
    inside a quoted field intact.
    """
    kwargs.setdefault('lineterminator', '\n')

    output = Writer(f, **kwargs)
    output.writerow(table.column_names)

    csvify = [data_type.csvify for data_type in table.column_types]

    for row in table.rows:
        output.writerow(tuple(csvify[i](value) for i, value in enumerate(row)))
