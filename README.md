# xml-alphabetizer-py

A Python and Tkinter port of [XML Alphabetizer](https://www.codeproject.com/Articles/166357/XML-Alphabetizer)
by Matt Heidenreich, based on the [jafin/XML-Sorter](https://github.com/jafin/XML-Sorter) fork.

## Run

Requires [Poetry](https://python-poetry.org) 2.

    poetry install
    poetry run xml-alphabetizer

Tkinter must be available (on Debian and Ubuntu: `apt install python3-tk`).
**Generate** writes `result.xml` in the current folder, replacing any existing one.

## Check

    poetry run ruff format --check .
    poetry run ruff check .
    poetry run pylint xml_alphabetizer tests
    poetry run pytest

To apply fixes: `poetry run ruff check --fix . && poetry run ruff format .`

## Behaviour

Like the original, the output has no XML declaration, comments or processing
instructions, and text mixed between child elements is dropped. Keep your source file.

Differences from the C# version:

- Ordering approximates .NET's culture-aware comparison (case is secondary), so
  punctuation and accented characters may sort differently.
- Empty elements stay `<a/>`.
- `.xml` is added to a file name only if the name as typed is not a file.

## Licence

[Code Project Open License 1.02](LICENSE.txt).
