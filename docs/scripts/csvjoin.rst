=======
csvjoin
=======

Description
===========

Merges two or more CSV tables together using a method analogous to SQL JOIN operation. By default it performs an inner join, but full outer, left outer, and right outer are also available via flags. Key columns are specified with the -c flag (either a single column which exists in all tables, or a comma-separated list of columns with one corresponding to each). If the columns flag is not provided then the tables will be merged "sequentially", that is they will be merged in row order with no filtering:

.. code-block:: none

   usage: csvjoin [-h] [-d DELIMITER] [-t] [-q QUOTECHAR] [-u {0,1,2,3}] [-b]
                  [-p ESCAPECHAR] [-z FIELD_SIZE_LIMIT] [-e ENCODING] [-L LOCALE]
                  [-S] [--blanks] [--null-value NULL_VALUES [NULL_VALUES ...]]
                  [--date-format DATE_FORMAT] [--datetime-format DATETIME_FORMAT]
                  [-H] [-K SKIP_LINES] [-v] [-l] [--zero] [-V] [-c COLUMNS]
                  [--outer] [--left] [--right] [-y SNIFF_LIMIT] [-I]
                  [FILE [FILE ...]]

   Execute a SQL-like join to merge CSV files on a specified column or columns.

   positional arguments:
     FILE                  The CSV files to operate on. If only one is specified,
                           it will be copied to STDOUT.

   optional arguments:
     -h, --help            show this help message and exit
     -c COLUMNS, --columns COLUMNS
                           The column name(s) on which to join. Should be either
                           one name (or index) or a comma-separated list with one
                           name (or index) per file, in the same order in which
                           the files were specified. If not specified, the two
                           files will be joined sequentially without matching.
     --outer               Perform a full outer join, rather than the default
                           inner join.
     --left                Perform a left outer join, rather than the default
                           inner join. If more than two files are provided this
                           will be executed as a sequence of left outer joins,
                           starting at the left.
     --right               Perform a right outer join, rather than the default
                           inner join. If more than two files are provided this
                           will be executed as a sequence of right outer joins,
                           starting at the right.
     -y SNIFF_LIMIT, --snifflimit SNIFF_LIMIT
                           Limit CSV dialect sniffing to the specified number of
                           bytes. Specify "0" to disable sniffing entirely, or
                           "-1" to sniff the entire file.
     -I, --no-inference    Disable type inference (and --locale, --date-format,
                           --datetime-format, --no-leading-zeroes) when parsing
                           the input.

   Note that the join operation requires reading all files into memory. Don't try
   this on very large files.

See also: :doc:`../common_arguments`.

Examples
========

.. code-block:: bash

   csvjoin -c 1 examples/join_a.csv examples/join_b.csv

Add two empty columns to the right of a CSV:

.. code-block:: bash

   echo "," | csvjoin examples/dummy.csv -

Add a single column to the right of a CSV:

.. code-block:: bash

   echo "new-column" | csvjoin examples/dummy.csv -


Joining on text identifiers
---------------------------

When a key looks like a number but represents a text identifier, check the
inferred type on *both* sides of a join. For example, the following files use
different identifiers for ``001`` and ``1``, and for ``010`` and ``10``.

``payments.csv``:

.. code-block:: none

   ExternalID,Amount
   1,75
   10,25
   999,50

``sites.csv``:

.. code-block:: none

   ExternalID,Site,Status
   001,North workshop,Open
   1,East branch,Open
   010,West depot,Closed

Compare these joins:

.. code-block:: bash

   csvjoin --left -c ExternalID payments.csv sites.csv
   csvjoin --no-leading-zeroes --left -c ExternalID payments.csv sites.csv
   csvjoin --no-inference --left -c ExternalID payments.csv sites.csv

With default inference, the first command returns four records instead of
three: payment ``1`` matches two sites and payment ``10`` incorrectly matches
``010``. The second command preserves leading zeroes in the lookup input,
but the type of the payment key is still inferred as a number, so every
payment is unmatched. With ``--no-inference``, both inputs are parsed as text:
only payment ``1`` matches East branch, and the other two payments remain
unmatched. The output has three records and the payment amounts still total
150 instead of 225.

The `reproducible identifier join check <https://spreadsheettoapp.ai/guides/duckdb-csv-identifier-joins#csvkit-joins>`_
provides the downloadable site fixture and compares these same cases with
``csvsql``. See :doc:`../tricks` for additional information about type inference.
