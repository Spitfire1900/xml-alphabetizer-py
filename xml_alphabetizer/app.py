"""Tkinter window for XML Alphabetizer.

Changed December 2026: ported to Python and Tkinter from XMLSorter/Form1.cs in
https://github.com/jafin/XML-Sorter, a fork of XML Alphabetizer by
Matt Heidenreich. Licensed under CPOL 1.02 (see LICENSE.txt).
"""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk

from lxml import etree

from xml_alphabetizer.sorter import AttributeOrder
from xml_alphabetizer.sorter import SortOptions
from xml_alphabetizer.sorter import sort_file

RESULT_FILE = 'result.xml'
# Listed in the same order as the AttributeOrder values.
ORDER_LABELS = ('None', 'Ascending', 'Descending')
FILE_TYPES = (('XML files', '*.xml'), ('Text files', '*.txt'), ('All files', '*'))
PADDING = 5


class AlphabetizerWindow:
    """The main form: its widgets and what the buttons do."""

    def __init__(self, root):
        self.source = tk.StringVar(root)
        self.min_depth = tk.StringVar(root, value='0')
        self.sort_attribute = tk.StringVar(root)

        frame = ttk.Frame(root, padding=2 * PADDING)
        frame.grid(sticky='nsew')
        _stretch(root, row=0, column=0)
        _stretch(frame, row=3, column=1)

        self.source_entry = self._add_source_row(frame)
        self._add_option_rows(frame)
        self.order_box = self._add_order_box(frame)
        self._add_buttons(frame)
        self.result_box = self._add_result_box(frame)

        root.bind('<Return>', lambda _event: self.generate())
        root.bind('<Escape>', lambda _event: self.reset())
        self.source_entry.focus_set()

    # Layout

    def _add_source_row(self, frame):
        label = ttk.Label(frame, text='Source XML')
        label.grid(row=0, column=0, sticky='w')

        entry = ttk.Entry(frame, textvariable=self.source)
        entry.grid(row=0, column=1, columnspan=2, sticky='ew', padx=PADDING)
        return entry

    def _add_option_rows(self, frame):
        depth_label = ttk.Label(frame, text='Minimum Tree Depth to Apply Sort At')
        depth_label.grid(row=1, column=0, sticky='w')

        depth_input = ttk.Spinbox(
            frame, from_=0, to=100, width=6, textvariable=self.min_depth
        )
        depth_input.grid(row=1, column=1, sticky='w', padx=PADDING, pady=PADDING)

        attribute_label = ttk.Label(frame, text='Sort By Attribute Name')
        attribute_label.grid(row=2, column=0, sticky='w')

        attribute_input = ttk.Entry(frame, textvariable=self.sort_attribute)
        attribute_input.grid(row=2, column=1, sticky='ew', padx=PADDING)

    def _add_order_box(self, frame):
        group = ttk.LabelFrame(frame, text='Sort Attributes', padding=PADDING)
        group.grid(row=1, column=2, rowspan=2, padx=PADDING)

        order_box = ttk.Combobox(group, values=ORDER_LABELS, state='readonly', width=11)
        order_box.current(AttributeOrder.NONE)
        order_box.grid()
        return order_box

    def _add_buttons(self, frame):
        buttons = (
            ('Browse...', self.browse),
            ('Generate', self.generate),
            ('Reset', self.reset),
        )
        for row, (text, command) in enumerate(buttons):
            button = ttk.Button(frame, text=text, command=command)
            button.grid(row=row, column=3)

    def _add_result_box(self, parent):
        frame = ttk.Frame(parent)
        frame.grid(row=3, column=0, columnspan=4, sticky='nsew', pady=(10, 0))
        _stretch(frame, row=0, column=0)

        text = tk.Text(frame, wrap='none', state='disabled', width=70, height=18)
        text.grid(row=0, column=0, sticky='nsew')

        vertical = ttk.Scrollbar(frame, orient='vertical', command=text.yview)
        vertical.grid(row=0, column=1, sticky='ns')

        horizontal = ttk.Scrollbar(frame, orient='horizontal', command=text.xview)
        horizontal.grid(row=1, column=0, sticky='ew')

        text.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        return text

    # Actions

    def browse(self):
        """Ask the user to pick a source file."""
        path = filedialog.askopenfilename(initialdir='.', filetypes=FILE_TYPES)
        if path:
            self.source.set(path)

    def generate(self):
        """Sort the source file, save the result and display it."""
        source = self.source.get().strip()
        if not source:
            messagebox.showwarning('File Name Error', 'Enter a filename!')
            return

        self.show_result('')
        try:
            output = sort_file(
                _with_xml_suffix(source), RESULT_FILE, self._read_options()
            )
        except FileNotFoundError as error:
            messagebox.showerror('File Not Found Error', f'File Not Found: {error}')
        except (OSError, ValueError, etree.Error) as error:
            messagebox.showerror('Error', f'Error: {error}')
        else:
            self.show_result(output)

    def reset(self):
        """Restore every field to its starting value."""
        self.source.set('')
        self.min_depth.set('0')
        self.sort_attribute.set('')
        self.order_box.current(AttributeOrder.NONE)
        self.show_result('')
        self.source_entry.focus_set()

    def show_result(self, content):
        """Replace the contents of the read-only result box."""
        self.result_box.configure(state='normal')
        self.result_box.delete('1.0', 'end')
        self.result_box.insert('1.0', content)
        self.result_box.configure(state='disabled')

    def _read_options(self):
        """Collect the settings from the form.

        Raises ValueError if the depth is not a whole number.
        """
        return SortOptions(
            min_depth=int(self.min_depth.get()),
            sort_attribute=self.sort_attribute.get(),
            attribute_order=AttributeOrder(self.order_box.current()),
        )


def _stretch(widget, row, column):
    """Let one row and column of ``widget`` grow when the window is resized."""
    widget.rowconfigure(row, weight=1)
    widget.columnconfigure(column, weight=1)


def _with_xml_suffix(name):
    """Add ``.xml`` to ``name``, unless it has it or already names a file."""
    if name.endswith('.xml') or Path(name).is_file():
        return name
    return f'{name}.xml'


def main():
    """Start the application."""
    root = tk.Tk()
    root.title('XML Alphabetizer')
    AlphabetizerWindow(root)
    root.mainloop()
