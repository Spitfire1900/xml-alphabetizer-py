"""Tests for the sorting logic."""

import pytest
from lxml import etree

from xml_alphabetizer.sorter import AttributeOrder
from xml_alphabetizer.sorter import SortOptions
from xml_alphabetizer.sorter import sort_element
from xml_alphabetizer.sorter import sort_file


def run(xml, **settings):
    """Sort an XML string and return it as a string."""
    sorted_root = sort_element(etree.fromstring(xml), SortOptions(**settings))
    return etree.tostring(sorted_root).decode()


@pytest.mark.parametrize(
    ('xml', 'settings', 'expected'),
    [
        pytest.param(
            '<r><b><d/><c/></b><a/></r>',
            {},
            '<r><a/><b><c/><d/></b></r>',
            id='sorts-by-tag-at-every-depth',
        ),
        pytest.param(
            '<r><b><d/><c/></b><a/></r>',
            {'min_depth': 1},
            '<r><b><c/><d/></b><a/></r>',
            id='min-depth-keeps-upper-elements',
        ),
        pytest.param(
            '<r><a k="2"/><b k="1"/><c/></r>',
            {'sort_attribute': 'k'},
            '<r><b k="1"/><a k="2"/><c/></r>',
            id='attribute-value-replaces-tag',
        ),
        pytest.param(
            '<r><B/><a/><b/></r>',
            {},
            '<r><a/><b/><B/></r>',
            id='case-is-secondary',
        ),
        pytest.param(
            '<r><a>x<!--c-->y</a></r>',
            {},
            '<r><a>xy</a></r>',
            id='keeps-leaf-text-drops-comments',
        ),
        pytest.param(
            '<p:r xmlns:p="urn:x"><p:b/><p:a/></p:r>',
            {},
            '<p:r xmlns:p="urn:x"><p:a/><p:b/></p:r>',
            id='keeps-namespace-prefixes',
        ),
    ],
)
def test_sort_element(xml, settings, expected):
    assert run(xml, **settings) == expected


@pytest.mark.parametrize(
    ('order', 'expected'),
    [
        (AttributeOrder.NONE, '<r b="1" c="2" a="3"/>'),
        (AttributeOrder.ASCENDING, '<r a="3" b="1" c="2"/>'),
        (AttributeOrder.DESCENDING, '<r c="2" b="1" a="3"/>'),
    ],
)
def test_attribute_order(order, expected):
    assert run('<r b="1" c="2" a="3"/>', attribute_order=order) == expected


def test_sort_file_writes_indented_output_without_declaration(tmp_path):
    source = tmp_path / 'in.xml'
    result = tmp_path / 'out.xml'
    source.write_text(
        '<?xml version="1.0"?>\n<r>\n <b/>\n <a/>\n</r>\n', encoding='utf-8'
    )

    output = sort_file(source, result)

    assert output == '<r>\n  <a/>\n  <b/>\n</r>\n'
    assert result.read_text(encoding='utf-8') == output
