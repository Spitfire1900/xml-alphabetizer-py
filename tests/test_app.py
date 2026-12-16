"""Tests for the window. They are skipped when no display is available."""

import tkinter as tk
from pathlib import Path

import pytest

from xml_alphabetizer import app


@pytest.fixture(name='window')
def fixture_window(tmp_path, monkeypatch):
    """A window working in an empty folder."""
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f'no display: {error}')
    root.withdraw()
    monkeypatch.chdir(tmp_path)
    yield app.AlphabetizerWindow(root)
    root.destroy()


@pytest.fixture(name='dialogs')
def fixture_dialogs(monkeypatch):
    """Record the titles of message boxes instead of showing them."""
    titles = []
    for name in ('showwarning', 'showerror'):
        monkeypatch.setattr(
            app.messagebox, name, lambda title, _message: titles.append(title)
        )
    return titles


def shown_text(window):
    """Return what the result box displays."""
    return window.result_box.get('1.0', 'end-1c')


def test_generate_shows_and_saves_result(window, dialogs, tmp_path):
    (tmp_path / 'in.xml').write_text('<r><b/><a/></r>', encoding='utf-8')
    window.source.set('in')

    window.generate()

    assert shown_text(window) == '<r>\n  <a/>\n  <b/>\n</r>\n'
    assert (tmp_path / app.RESULT_FILE).read_text(encoding='utf-8') == shown_text(
        window
    )
    assert not dialogs


@pytest.mark.parametrize(
    ('source', 'min_depth', 'title'),
    [
        ('', '0', 'File Name Error'),
        ('missing', '0', 'File Not Found Error'),
        ('bad.xml', '0', 'Error'),
        ('good.xml', 'abc', 'Error'),
    ],
)
def test_generate_reports_problems(window, dialogs, source, min_depth, title):
    # The window fixture has made an empty folder the current one.
    Path('bad.xml').write_text('<r>', encoding='utf-8')
    Path('good.xml').write_text('<r/>', encoding='utf-8')
    window.source.set(source)
    window.min_depth.set(min_depth)

    window.generate()

    assert dialogs == [title]


def test_reset_restores_defaults(window):
    window.source.set('in')
    window.min_depth.set('3')
    window.sort_attribute.set('id')
    window.order_box.current(1)
    window.show_result('old')

    window.reset()

    assert window.source.get() == ''
    assert window.min_depth.get() == '0'
    assert window.sort_attribute.get() == ''
    assert window.order_box.current() == 0
    assert shown_text(window) == ''
