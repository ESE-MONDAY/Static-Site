
import os
import sys
import shutil
from block_markdown import markdown_to_html_node

def extract_title(markdown: str) -> str:
    """
    Extracts the first occurrence of an h1 heading element (# ) from a document.
    Strips the '#' and leading/trailing whitespace, raising an exception if missing.
    """
    lines = markdown.split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    raise Exception("❌ Architectural compilation failure: No valid H1 title block found.")


def generate_page(from_path: str, template_path: str, dest_path: str, basepath: str) -> None:
    """
    Reads a Markdown file, converts it to HTML, injects variables, 
    and replaces root assets links with the targeted basepath prefix.
    """
    print(f" 📄 Generating page from {from_path} to {dest_path} using {template_path} [Basepath: '{basepath}']")
    
    with open(from_path, "r", encoding="utf-8") as f:
        markdown_content = f.read()
        
    with open(template_path, "r", encoding="utf-8") as f:
        template_content = f.read()
        
    title = extract_title(markdown_content)
    html_node = markdown_to_html_node(markdown_content)
    html_content = html_node.to_html()
    
    final_html = template_content.replace("{{ Title }}", title)
    final_html = final_html.replace("{{ Content }}", html_content)
    
    final_html = final_html.replace('href="/', f'href="{basepath}')
    final_html = final_html.replace('src="/', f'src="{basepath}')
    
    dest_dir = os.path.dirname(dest_path)
    if dest_dir and not os.path.exists(dest_dir):
        os.makedirs(dest_dir, exist_ok=True)
        
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(final_html)


def generate_pages_recursive(dir_path_content: str, template_path: str, dest_dir_path: str, basepath: str) -> None:
    """
    Crawls content directory tree recursively, applying basepath settings to all views.
    """
    print(f" 🔍 Crawling content tree: '{dir_path_content}' ──> Target Location: '{dest_dir_path}'")
    
    for root, dirs, files in os.walk(dir_path_content):
        for file in files:
            if file.endswith(".md"):
                from_path = os.path.join(root, file)
                rel_path = os.path.relpath(from_path, dir_path_content)
                html_filename = os.path.splitext(rel_path)[0] + ".html"
                dest_path = os.path.join(dest_dir_path, html_filename)
                
                generate_page(from_path, template_path, dest_path, basepath)


def clear_and_copy_directory(src_dir: str, dst_dir: str) -> None:
    """
    Cleans out the target destination path completely, then recursively 
    replicates the source directory trees.
    """
    if os.path.exists(dst_dir):
        print(f" 🧹 Purging old artifacts from target: {dst_dir}")
        shutil.rmtree(dst_dir)
        
    print(f" 📁 Creating fresh destination directory root: {dst_dir}")
    os.mkdir(dst_dir)
    _copy_recursive(src_dir, dst_dir)


def _copy_recursive(src_current: str, dst_current: str) -> None:
    items = os.listdir(src_current)
    for item in items:
        src_item_path = os.path.join(src_current, item)
        dst_item_path = os.path.join(dst_current, item)
        
        if os.path.isfile(src_item_path):
            shutil.copy(src_item_path, dst_item_path)
        else:
            os.mkdir(dst_item_path)
            _copy_recursive(src_item_path, dst_item_path)


def main() -> None:
    basepath = "/"
    if len(sys.argv) > 1:
        basepath = sys.argv[1]

    source_target = "./static"
    destination_target = "./docs" 
    
    print(" Booting up Static Site Generation pipeline...")
    clear_and_copy_directory(source_target, destination_target)
    generate_pages_recursive("./content", "./template.html", destination_target, basepath)
    print(" Compilation verification completed successfully.")

if __name__ == "__main__":
    main()