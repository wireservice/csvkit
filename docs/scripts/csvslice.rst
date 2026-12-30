========
csvslice
========

Description
===========

Select a range of rows from a CSV file, preserving the header row:

.. code-block:: none

   csvslice [-s START_ROW] [-n NUM_ROWS] [FILE]

Arguments
=========

``-s START_ROW, --start-row START_ROW``
    The first data row to output, starting at 0. Defaults to the first row.

``-n NUM_ROWS, --num-rows NUM_ROWS``
    The maximum number of data rows to output. Defaults to all remaining rows.
    A value of 0 outputs only the header.

See also: :doc:`../common_arguments`.

The header is not counted as a data row. Row numbers refer to CSV records,
so a quoted field containing line breaks is part of a single row. Values are
preserved without type inference. With ``--no-header-row``, default column names
are generated and the first input row is treated as data.

``--skip-lines`` skips physical lines before the input header, as in other tools.
``--zero`` applies to column numbers and does not change ``--start-row``.
``--linenumbers`` numbers the output data rows starting at 1.

The input is streamed: only rows up to the end of the requested slice are read.
The output is written to standard output, so it can be piped to another command
or redirected to a file. Empty input produces no output. A slice starting after
the last data row produces only the header.

Examples
========

Output the first ten data rows, with their header:

.. code-block:: bash

   csvslice -n 10 examples/realdata/FY09_EDU_Recipients_by_State.csv

Output ten data rows, starting at zero-based row 10:

.. code-block:: bash

   csvslice -s 10 -n 10 examples/realdata/FY09_EDU_Recipients_by_State.csv

Skip the first ten data rows and output the rest:

.. code-block:: bash

   csvslice -s 10 examples/realdata/FY09_EDU_Recipients_by_State.csv
