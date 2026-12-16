"""Tests for the sorting logic."""

import tempfile
import unittest
from pathlib import Path

from lxml import etree

from xml_alphabetizer.sorter import AttributeOrder
from xml_alphabetizer.sorter import SortOptions
from xml_alphabetizer.sorter import sort_element
from xml_alphabetizer.sorter import sort_file


def run(xml, **settings):
    """Sort an XML string and return it as a string."""
    sorted_root = sort_element(etree.fromstring(xml), SortOptions(**settings))
    return etree.tostring(sorted_root).decode()


class SortElementTest(unittest.TestCase):
    """Behaviour of ``sort_element``."""

    def test_sorts_by_tag_at_every_depth(self):
        self.assertEqual(
            run('<r><b><d/><c/></b><a/></r>'), '<r><a/><b><c/><d/></b></r>'
        )

    def test_level_keeps_upper_elements_in_place(self):
        self.assertEqual(
            run('<r><b><d/><c/></b><a/></r>', min_depth=1),
            '<r><b><c/><d/></b><a/></r>',
        )

    def test_attribute_value_replaces_tag_as_key(self):
        self.assertEqual(
            run('<r><a k="2"/><b k="1"/><c/></r>', sort_attribute='k'),
            '<r><b k="1"/><a k="2"/><c/></r>',
        )

    def test_attribute_order(self):
        xml = '<r b="1" c="2" a="3"/>'
        self.assertEqual(run(xml), xml)
        self.assertEqual(
            run(xml, attribute_order=AttributeOrder.ASCENDING), '<r a="3" b="1" c="2"/>'
        )
        self.assertEqual(
            run(xml, attribute_order=AttributeOrder.DESCENDING),
            '<r c="2" b="1" a="3"/>',
        )

    def test_case_is_secondary(self):
        self.assertEqual(run('<r><B/><a/><b/></r>'), '<r><a/><b/><B/></r>')

    def test_keeps_leaf_text_and_drops_comments(self):
        self.assertEqual(run('<r><a>x<!--c-->y</a></r>'), '<r><a>xy</a></r>')

    def test_keeps_namespace_prefixes(self):
        xml = '<p:r xmlns:p="urn:x"><p:b/><p:a/></p:r>'
        self.assertEqual(run(xml), '<p:r xmlns:p="urn:x"><p:a/><p:b/></p:r>')


class SortFileTest(unittest.TestCase):
    """Behaviour of ``sort_file``."""

    def test_writes_indented_output_without_declaration(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder, 'in.xml')
            result = Path(folder, 'out.xml')
            source.write_text('<?xml version="1.0"?>\n<r>\n <b/>\n <a/>\n</r>\n')
            output = sort_file(source, result)
            self.assertEqual(output, '<r>\n  <a/>\n  <b/>\n</r>\n')
            self.assertEqual(result.read_text(encoding='utf-8'), output)


if __name__ == '__main__':
    unittest.main()
