from htmlnode import ParentNode, LeafNode
from textnode import text_node_to_html_node
from inline_markdown import text_to_textnodes
from enum import Enum


def markdown_to_blocks(markdown: str) -> list[str]:
    """
    Takes a raw markdown document string, cuts it into distinct blocks 
    separated by blank lines, strips whitespace, and removes empty blocks.
    """
   
    raw_blocks = markdown.split("\n\n")
    filtered_blocks = []
    
    for block in raw_blocks:
       
        cleaned_block = block.strip()
        
        
        if cleaned_block != "":
            filtered_blocks.append(cleaned_block)
            
    return filtered_blocks





class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def block_to_block_type(block: str) -> BlockType:
    """
    Analyzes a pre-stripped structural Markdown block string 
    and classifies it into its specific BlockType enum target.
    """
    
    if block.startswith("#"):
        words = block.split(" ")
        if len(words) > 1 and 1 <= len(words[0]) <= 6 and all(char == "#" for char in words[0]):
            return BlockType.HEADING

    
    if block.startswith("```") and block.endswith("```") and len(block) >= 6:
        return BlockType.CODE

  
    lines = block.split("\n")

    if block.startswith(">"):
        is_quote = True
        for line in lines:
            if not line.startswith(">"):
                is_quote = False
                break
        if is_quote:
            return BlockType.QUOTE

  
    if block.startswith("- "):
        is_unordered = True
        for line in lines:
            if not line.startswith("- "):
                is_unordered = False
                break
        if is_unordered:
            return BlockType.UNORDERED_LIST

   
    if block.startswith("1. "):
        is_ordered = True
        for i in range(len(lines)):
            expected_prefix = f"{i + 1}. "
            if not lines[i].startswith(expected_prefix):
                is_ordered = False
                break
        if is_ordered:
            return BlockType.ORDERED_LIST

   
    return BlockType.PARAGRAPH

def markdown_to_html_node(markdown: str) -> ParentNode:
    """
    Orchestrates the ultimate transition from a raw Markdown document 
    into a single top-level <div> ParentNode tracking all nested layouts.
    """
    # 1. Fragment document into separate block strings
    blocks = markdown_to_blocks(markdown)
    child_nodes = []

    # 2. Iterate and dynamically convert each block segment
    for block in blocks:
        block_type = block_to_block_type(block)
        
        match block_type:
            case BlockType.HEADING:
                child_nodes.append(_create_heading_node(block))
            case BlockType.CODE:
                child_nodes.append(_create_code_node(block))
            case BlockType.QUOTE:
                child_nodes.append(_create_quote_node(block))
            case BlockType.UNORDERED_LIST:
                child_nodes.append(_create_unordered_list_node(block))
            case BlockType.ORDERED_LIST:
                child_nodes.append(_create_ordered_list_node(block))
            case BlockType.PARAGRAPH:
                child_nodes.append(_create_paragraph_node(block))

    # 3. Enclose all block results underneath a single div umbrella element
    return ParentNode("div", child_nodes)


def text_to_children(text: str) -> list:
    """
    Shared helper: converts a single line text block string into an HTMLNode
    children list by running it through the inline text tokenizer pipeline.
    """
    text_nodes = text_to_textnodes(text)
    html_children = []
    for text_node in text_nodes:
        html_children.append(text_node_to_html_node(text_node))
    return html_children


# ----------------------------------------------------------------------
# Clean Internal Struct Extraction Sub-Handlers
# ----------------------------------------------------------------------

def _create_heading_node(block: str) -> ParentNode:
    words = block.split(" ", 1)
    level = len(words[0])  # Count the '#' marks to determine heading size
    content = words[1] if len(words) > 1 else ""
    return ParentNode(f"h{level}", text_to_children(content))


def _create_code_node(block: str) -> ParentNode:
    lines = block.split("\n")
    if len(lines) >= 2:
        raw_content = "\n".join(lines[1:-1])
    else:
        raw_content = block.strip("`")
        
    code_leaf = LeafNode("code", raw_content + "\n")
    return ParentNode("pre", [code_leaf])


def _create_quote_node(block: str) -> ParentNode:
    lines = block.split("\n")
    cleaned_lines = []
    for line in lines:
        # Strip the leading '>' marker character and any single immediate space cushion
        if line.startswith("> "):
            cleaned_lines.append(line[2:])
        elif line.startswith(">"):
            cleaned_lines.append(line[1:])
        else:
            cleaned_lines.append(line)
    # Join multiline quotes back together using spaces or single line breaks
    combined_content = " ".join(cleaned_lines)
    return ParentNode("blockquote", text_to_children(combined_content))


def _create_unordered_list_node(block: str) -> ParentNode:
    lines = block.split("\n")
    list_items = []
    for line in lines:
        # Strip the leading '- ' character cushion away from list content
        content = line[2:] if line.startswith("- ") else line
        list_items.append(ParentNode("li", text_to_children(content)))
    return ParentNode("ul", list_items)


def _create_ordered_list_node(block: str) -> ParentNode:
    lines = block.split("\n")
    list_items = []
    for line in lines:
        # Strip off the dynamic 'X. ' counting indicator sequence from line start
        words = line.split(" ", 1)
        content = words[1] if len(words) > 1 else ""
        list_items.append(ParentNode("li", text_to_children(content)))
    return ParentNode("ol", list_items)


def _create_paragraph_node(block: str) -> ParentNode:
    # Assignment Tip requirement: Flatten interior line breaks inside paragraphs into simple spaces
    flattened_text = " ".join(block.split("\n"))
    return ParentNode("p", text_to_children(flattened_text))