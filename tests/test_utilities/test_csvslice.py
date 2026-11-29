import io
import sys
from unittest.mock import patch

from csvkit.utilities.csvslice import CSVSlice, launch_new_instance
from tests.utils import CSVKitTestCase, EmptyFileTests, stdin_as_string


class TestCSVSlice(CSVKitTestCase, EmptyFileTests):
    Utility = CSVSlice

    def test_launch_new_instance(self):
        with patch.object(sys, 'argv', ['csvslice', 'examples/dummy.csv']):
            launch_new_instance()

    def test_default(self):
        self.assertRows(['examples/test_utf8.csv'], [
            ['foo', 'bar', 'baz'],
            ['1', '2', '3'],
            ['4', '5', 'ʤ'],
        ])

    def test_head(self):
        self.assertRows(['-n', '1', 'examples/test_utf8.csv'], [
            ['foo', 'bar', 'baz'],
            ['1', '2', '3'],
        ])

    def test_slice(self):
        self.assertRows(['-s', '1', '-n', '1', 'examples/test_utf8.csv'], [
            ['foo', 'bar', 'baz'],
            ['4', '5', 'ʤ'],
        ])

    def test_start_without_limit(self):
        self.assertRows(['--start-row', '1', 'examples/test_utf8.csv'], [
            ['foo', 'bar', 'baz'],
            ['4', '5', 'ʤ'],
        ])

    def test_zero_rows(self):
        self.assertRows(['--num-rows', '0', 'examples/dummy.csv'], [['a', 'b', 'c']])

    def test_start_after_end(self):
        self.assertRows(['-s', '10', 'examples/dummy.csv'], [['a', 'b', 'c']])

    def test_limit_after_end(self):
        self.assertRows(['-n', '10', 'examples/dummy.csv'], [
            ['a', 'b', 'c'],
            ['1', '2', '3'],
        ])

    def test_no_header_row(self):
        self.assertRows(['-H', '-s', '1', '-n', '1', 'examples/test_utf8.csv'], [
            ['a', 'b', 'c'],
            ['1', '2', '3'],
        ])

    def test_skip_lines(self):
        self.assertRows(['-K', '3', '-n', '1', 'examples/test_skip_lines.csv'], [
            ['a', 'b', 'c'],
            ['1', '2', '3'],
        ])

    def test_linenumbers(self):
        self.assertRows(['-l', '-s', '1', 'examples/test_utf8.csv'], [
            ['line_number', 'foo', 'bar', 'baz'],
            ['1', '4', '5', 'ʤ'],
        ])

    def test_compressed(self):
        self.assertRows(['-n', '1', 'examples/dummy.csv.gz'], [
            ['a', 'b', 'c'],
            ['1', '2', '3'],
        ])

    def test_stdin_with_multiline_fields(self):
        data = b'id;value\n001;"two\nlines"\n002;null\n003;last\n'
        with stdin_as_string(io.BytesIO(data)):
            self.assertRows(['-d', ';', '-s', '1', '-n', '1'], [
                ['id', 'value'],
                ['002', 'null'],
            ])

    def test_zero_start_and_preserve_values(self):
        data = b'id,value\n001,"two\nlines"\n002,null\n'
        with stdin_as_string(io.BytesIO(data)):
            self.assertRows(['--zero', '-s', '0', '-n', '1', '-'], [
                ['id', 'value'],
                ['001', 'two\nlines'],
            ])

    def test_header_only(self):
        with stdin_as_string(io.BytesIO(b'a,b\n')):
            self.assertRows(['-n', '1'], [['a', 'b']])

    def test_empty_no_header_row(self):
        with stdin_as_string(io.BytesIO(b'')):
            self.assertRows(['-H'], [])

    def test_stops_reading_at_limit(self):
        class LimitedInput(io.StringIO):
            def __next__(self):
                if self.tell() == len('a\n1\n'):
                    raise AssertionError('Read beyond the requested slice')
                return super().__next__()

        with patch.object(CSVSlice, '_open_input_file', return_value=LimitedInput('a\n1\n2\n')):
            self.assertRows(['-n', '1'], [['a'], ['1']])

        with patch.object(CSVSlice, '_open_input_file', return_value=LimitedInput('a\n1\n2\n')):
            self.assertRows(['-s', '10', '-n', '0'], [['a']])

    def test_invalid_start(self):
        for value in ['-1', '-2']:
            with self.subTest(value=value):
                self.assertError(launch_new_instance, ['-s', value], '--start-row must be at least 0.')

    def test_invalid_count(self):
        self.assertError(launch_new_instance, ['-n', '-1'], '--num-rows must be at least 0.')
