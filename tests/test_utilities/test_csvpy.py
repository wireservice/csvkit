import pytest

from csvkit.utilities.csvpy import CSVPy


@pytest.mark.parametrize(('options', 'expression', 'expected'), [
    ([], 'list(reader)', "[['a', 'b', 'c'], ['1', '2', '3']]"),
    (['--dict'], "next(reader)['b']", '2'),
    (['--agate'], "table.rows[0]['b']", '2'),
])
def test_run_script(tmp_path, capsys, options, expression, expected):
    script = tmp_path / 'analyze.py'
    script.write_text(f'if __name__ == "__main__":\n    print({expression})\n', encoding='utf-8')

    CSVPy([*options, '-f', str(script), 'examples/dummy.csv']).run()

    assert capsys.readouterr().out == expected + '\n'
