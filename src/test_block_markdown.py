
import unittest
from block_markdown import markdown_to_blocks, block_to_block_type, BlockType, markdown_to_html_node

from main import extract_title

class TestTitleExtraction(unittest.TestCase):
    def test_extract_title_standard(self):
        self.assertEqual(extract_title("# Welcome To The Club"), "Welcome To The Club")
        self.assertEqual(extract_title("  #   Whitespace Cushion Cleanup  "), "Whitespace Cushion Cleanup")

    def test_extract_title_multiline(self):
        md = "Some introductory filler text\n\n# Dynamic Target Heading\n\nMore content strings..."
        self.assertEqual(extract_title(md), "Dynamic Target Heading")

    def test_extract_title_exception_trigger(self):
        # Ensure structural layouts missing clean level-1 targets blow the stack cleanly
        with self.assertRaises(Exception):
            extract_title("## Leading text but missing actual H1 header layout")
        with self.assertRaises(Exception):
            extract_title("#MissingSpaceAfterHashSymbol")

class TestBlockMarkdown(unittest.TestCase):
    def test_markdown_to_blocks_standard(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        expected = [
            "This is **bolded** paragraph",
            "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
            "- This is a list\n- with items",
        ]
        self.assertEqual(markdown_to_blocks(md), expected)

    def test_markdown_to_blocks_excess_newlines(self):
        md = """
# This is a title




This is a paragraph trailing far below.
"""
        expected = [
            "# This is a title",
            "This is a paragraph trailing far below."
        ]
        self.assertEqual(markdown_to_blocks(md), expected)

    
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>"
        self.assertEqual(html, expected)

    def test_codeblock(self):
        
        md = """```
This is text that _should_ remain
the **same** even with inline stuff
```"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>"
        self.assertEqual(html, expected)

    def test_headings_and_lists(self):
        md = """
# This is a heading

- Item 1 with **bold** text
- Item 2 with _italic_ text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><h1>This is a heading</h1><ul><li>Item 1 with <b>bold</b> text</li><li>Item 2 with <i>italic</i> text</li></ul></div>"
        self.assertEqual(html, expected)


class TestBlockTypeClassification(unittest.TestCase):
    def test_block_to_block_type_heading(self):
        self.assertEqual(block_to_block_type("# Heading 1"), BlockType.HEADING)
        self.assertEqual(block_to_block_type("###### Heading 6"), BlockType.HEADING)
       
        self.assertEqual(block_to_block_type("#Heading1"), BlockType.PARAGRAPH)

    def test_block_to_block_type_code(self):
        code_block = """```
def hello():
    print('world')
```"""
        self.assertEqual(block_to_block_type(code_block), BlockType.CODE)

    def test_block_to_block_type_quote(self):
        quote_block = "> This is a quote line\n> and a second quote line"
        self.assertEqual(block_to_block_type(quote_block), BlockType.QUOTE)
        
        broken_quote = "> Line one\nLine two missing bracket"
        self.assertEqual(block_to_block_type(broken_quote), BlockType.PARAGRAPH)

    def test_block_to_block_type_unordered_list(self):
        ul = "- Item 1\n- Item 2\n- Item 3"
        self.assertEqual(block_to_block_type(ul), BlockType.UNORDERED_LIST)

    def test_block_to_block_type_ordered_list(self):
        ol = "1. First\n2. Second\n3. Third"
        self.assertEqual(block_to_block_type(ol), BlockType.ORDERED_LIST)
        
        broken_ol = "1. First\n3. Broken step item"
        self.assertEqual(block_to_block_type(broken_ol), BlockType.PARAGRAPH)
    

if __name__ == "__main__":
    unittest.main()