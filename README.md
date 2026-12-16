# XML Alphabetizer

A Python and Tkinter port of [XML Alphabetizer](https://www.codeproject.com/Articles/166357/XML-Alphabetizer)
by Matt Heidenreich, based on the [jafin/XML-Sorter](https://github.com/jafin/XML-Sorter) fork.

## Run

    python3 -m venv .venv
    .venv/bin/pip install -e '.[dev]'
    .venv/bin/xml-alphabetizer

Tkinter must be available (on Debian and Ubuntu: `apt install python3-tk`).
**Generate** writes `result.xml` in the current folder, replacing any existing one.

## Check

    .venv/bin/ruff format --check .
    .venv/bin/ruff check .
    .venv/bin/pylint xml_alphabetizer tests
    .venv/bin/python -m unittest

To apply fixes: `.venv/bin/ruff check --fix . && .venv/bin/ruff format .`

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
