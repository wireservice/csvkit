======================
Contributing to csvkit
======================

csvkit actively encourages contributions from people of all genders, races, ethnicities, ages, creeds, nationalities, persuasions, alignments, sizes, shapes, and journalistic affiliations. You are welcome here.

We seek contributions from developers and non-developers of all skill levels. We will typically accept bug fixes and documentation updates with minimal fuss.

Before starting a discussion or opening a pull request, read the `contribution rules <https://github.com/wireservice/.github/blob/main/CONTRIBUTING.md>`__.

Before making any changes or additions to csvkit, please be sure to read the rest of this document, especially the "Principles of development" section.

Getting started
===============

.. code-block:: bash

   git clone git://github.com/wireservice/csvkit.git
   cd csvkit
   pip install -e .[test]

Principles of development
=========================

csvkit is to tables as Unix text processing commands (cut, grep, cat, sort) are to text. As such, csvkit adheres to `the Unix philosophy <https://en.wikipedia.org/wiki/Unix_philosophy>`_.

#. Small is beautiful.
#. Make each program do one thing well.
#. Build a prototype as soon as possible.
#. Choose portability over efficiency.
#. Store data in flat text files.
#. Use software leverage to your advantage.
#. Use shell scripts to increase leverage and portability.
#. Avoid captive user interfaces.
#. Make every program a filter.

As there is no single, standard CSV format, csvkit encourages popular formatting options:

* Output targets broad compatibility: Quoting is done with double-quotes and only when required. Fields are delimited with commas. Rows are terminated with Unix line endings ("\\n").

* Output favors consistency over brevity: Numbers always include at least one decimal place, even if they are round. Dates and times are output in ISO 8601 format. Null values are rendered as empty strings.

How to contribute
=================

Only collaborators can open issues and pull requests. To contribute:

#. Search the `discussions <https://github.com/wireservice/csvkit/discussions>`_ and `issues <https://github.com/wireservice/csvkit/issues>`_, in case someone has already reported the bug or proposed the change.
#. If not, `start a discussion <https://github.com/wireservice/csvkit/discussions/new/choose>`_. For a bug, include the command, a small input file and the output.
#. If a maintainer accepts the change, they'll open an issue and make the change. You'll be credited in the AUTHORS file.

If you're a collaborator:

#. Write tests for any changes to the code's behavior. Follow the format of the tests in the ``tests/`` directory. You can run tests with the command ``pytest``.
#. Write the code. Try to be consistent with the style and organization of the existing code.
#. Write documentation for any user-facing features, and add an entry to the changelog.
#. Open a pull request.

A note on new tools
===================

As a general rule, csvkit is no longer adding new tools. This is the result of limited maintenance time as well as a desire to keep the toolkit focused on the most common use cases. Exceptions may be made to this rule on a case-by-case basis. We, of course, welcome patches to improve existing tools or add useful features.

If you decide to build your own tool, we encourage you to create and maintain it as a separate Python package. You will probably want to use the `agate <https://agate.readthedocs.io/>`_ library, which csvkit uses for most of its CSV reading and writing. Doing so will safe time and make it easier to maintain common behavior with csvkit’s core tools.

Streaming versus buffering
==========================

csvkit tools operate in one of two fashions: Some, such as :doc:`/scripts/csvsort`, buffer their entire input into memory before writing any output. Other tools—those that can operate on individual records—write write a row immediately after reading a row. Records are "streamed" through the tool. Streaming tools produce output faster and require less memory than buffering tools.

For performance reasons tools should always offer streaming when possible. If a new feature would undermine streaming functionality it must be balanced against the utility of having a tool that can efficiently operate over large datasets.

Currently, the following tools stream:

* :doc:`/scripts/csvclean`
* :doc:`/scripts/csvcut`
* :doc:`/scripts/csvformat` unless :code:`--quoting 2` is set
* :doc:`/scripts/csvgrep`
* :doc:`/scripts/csvstack`
* :doc:`/scripts/sql2csv`

Currently, the following tools buffer:

* :doc:`/scripts/csvjoin`
* :doc:`/scripts/csvjson` unless :code:`--stream --no-inference --snifflimit 0` is set and :code:`--skip-lines` isn't set
* :doc:`/scripts/csvlook`
* :doc:`/scripts/csvpy`
* :doc:`/scripts/csvsort`
* :doc:`/scripts/csvsql`
* :doc:`/scripts/csvstat`
* :doc:`/scripts/in2csv` unless :code:`--format ndjson --no-inference` is set, or unless :code:`--format csv --no-inference --snifflimit 0` is set and :code:`--no-header-row` and :code:`--skip-lines` aren't set

Legalese
========

To the extent that contributors care, they should keep the following legal mumbo-jumbo in mind:

The source of csvkit and therefore of any contributions are licensed under the permissive `MIT license <https://www.opensource.org/licenses/mit-license.php>`_. By contributing, you are agreeing to release your contribution under this license. You will be acknowledged in the AUTHORS file. As the owner of your specific contributions you retain the right to privately relicense your specific contributions (and no others), however, the released version of the code can never be retracted or relicensed.
