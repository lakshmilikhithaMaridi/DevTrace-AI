import ast
import os
from html.parser import HTMLParser


# --------------------------------------------------
# SPLIT LARGE BLOCKS WITH OVERLAP
# --------------------------------------------------

def split_large_block(lines, start_line, chunk_size, overlap):

    chunks = []
    current_lines = []
    current_size = 0
    chunk_start = start_line
    index = 0

    while index < len(lines):

        line = lines[index]
        line_size = len(line) + 1

        # Handle a line larger than the chunk size separately.
        if line_size > chunk_size:

            if current_lines:
                chunks.append({
                    "start_line": chunk_start,
                    "end_line": start_line + index - 1,
                    "content": "\n".join(current_lines)
                })

                current_lines = []
                current_size = 0

            chunks.append({
                "start_line": start_line + index,
                "end_line": start_line + index,
                "content": line
            })

            index += 1
            chunk_start = start_line + index
            continue

        # Create a new chunk when the current chunk is full.
        if current_lines and current_size + line_size > chunk_size:

            chunks.append({
                "start_line": chunk_start,
                "end_line": chunk_start + len(current_lines) - 1,
                "content": "\n".join(current_lines)
            })

            # Preserve previous lines for overlap.
            overlap_lines = []
            overlap_size = 0

            for previous_line in reversed(current_lines):

                previous_size = len(previous_line) + 1

                if overlap_size + previous_size > overlap:
                    break

                overlap_lines.insert(0, previous_line)
                overlap_size += previous_size

            # Remove overlap if it prevents the next line from fitting.
            while (
                overlap_lines
                and overlap_size + line_size > chunk_size
            ):
                removed_line = overlap_lines.pop(0)
                overlap_size -= len(removed_line) + 1

            current_lines = overlap_lines
            chunk_start = start_line + index - len(overlap_lines)
            current_size = overlap_size

        current_lines.append(line)
        current_size += line_size
        index += 1

    # Save the remaining lines.
    if current_lines:

        chunks.append({
            "start_line": chunk_start,
            "end_line": start_line + len(lines) - 1,
            "content": "\n".join(current_lines)
        })

    return chunks


# --------------------------------------------------
# HTML ELEMENT PARSER
# --------------------------------------------------

class ProjectHTMLParser(HTMLParser):

    def __init__(self):
        super().__init__()

        self.elements = []
        self.stack = []
        self.current_element = None

        self.target_tags = {
            "article",
            "section"
        }

        self.target_classes = {
            "project-card",
            "project",
            "portfolio-item"
        }

        self.void_tags = {
            "area", "base", "br", "col", "embed",
            "hr", "img", "input", "link", "meta",
            "param", "source", "track", "wbr"
        }

    def handle_starttag(self, tag, attrs):

        attributes = dict(attrs)

        classes = set(
            attributes.get("class", "").split()
        )

        is_target = (
            tag in self.target_tags
            or bool(classes.intersection(self.target_classes))
        )

        if is_target and self.current_element is None:

            self.current_element = {
                "depth": 0,
                "lines": []
            }

        if self.current_element is not None:

            self.current_element["lines"].append(
                self.get_starttag_text()
            )

            if tag not in self.void_tags:
                self.current_element["depth"] += 1

        if tag not in self.void_tags:
            self.stack.append(tag)

    def handle_endtag(self, tag):

        if self.current_element is not None:

            self.current_element["lines"].append(
                f"</{tag}>"
            )

            if tag not in self.void_tags:
                self.current_element["depth"] -= 1

            if self.current_element["depth"] <= 0:

                content = "\n".join(
                    self.current_element["lines"]
                )

                self.elements.append(content)
                self.current_element = None

        if tag in self.stack:

            index = len(self.stack) - 1 - self.stack[::-1].index(tag)
            self.stack = self.stack[:index]

    def handle_data(self, data):

        if self.current_element is not None:
            self.current_element["lines"].append(data)

    def handle_entityref(self, name):

        if self.current_element is not None:
            self.current_element["lines"].append(f"&{name};")

    def handle_charref(self, name):

        if self.current_element is not None:
            self.current_element["lines"].append(f"&#{name};")


# --------------------------------------------------
# HTML-AWARE CHUNKING
# --------------------------------------------------

def chunk_html(file_name, content, chunk_size, overlap):

    parser = ProjectHTMLParser()
    parser.feed(content)
    parser.close()

    chunks = []

    for element in parser.elements:

        if len(element) <= chunk_size * 2:

            chunks.append({
                "chunk_id": len(chunks) + 1,
                "file_name": file_name,
                "chunk_type": "HTML Element",
                "content": element
            })

        else:

            parts = split_large_block(
                element.splitlines(),
                1,
                chunk_size,
                overlap
            )

            for part in parts:

                chunks.append({
                    "chunk_id": len(chunks) + 1,
                    "file_name": file_name,
                    "chunk_type": "HTML Element",
                    "start_line": part["start_line"],
                    "end_line": part["end_line"],
                    "content": part["content"]
                })

    return chunks


# --------------------------------------------------
# MAIN CODE CHUNKING
# --------------------------------------------------

def chunk_code(file_name, content, chunk_size=1000, overlap=150):

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    chunks = []

    extension = os.path.splitext(file_name)[1].lower()
    lines = content.splitlines()

    if not lines:
        return chunks

    # PYTHON AST CHUNKING

    if extension == ".py":

        try:

            tree = ast.parse(content)

            current_chunk = []
            current_size = 0
            chunk_start = 1

            def save_chunk(end_line):

                if not current_chunk:
                    return

                chunks.append({
                    "chunk_id": len(chunks) + 1,
                    "file_name": file_name,
                    "chunk_type": "Python Code",
                    "start_line": chunk_start,
                    "end_line": end_line,
                    "content": "\n".join(current_chunk)
                })

            for node in tree.body:

                node_start = node.lineno
                node_end = node.end_lineno

                node_lines = lines[node_start - 1:node_end]
                node_code = "\n".join(node_lines)

                if len(node_code) > chunk_size:

                    if current_chunk:
                        save_chunk(node_start - 1)
                        current_chunk.clear()
                        current_size = 0

                    parts = split_large_block(
                        node_lines,
                        node_start,
                        chunk_size,
                        overlap
                    )

                    for part in parts:

                        chunks.append({
                            "chunk_id": len(chunks) + 1,
                            "file_name": file_name,
                            "chunk_type": "Python Code",
                            "start_line": part["start_line"],
                            "end_line": part["end_line"],
                            "content": part["content"]
                        })

                    chunk_start = node_end + 1
                    continue

                if current_chunk and current_size + len(node_code) > chunk_size:

                    save_chunk(node_start - 1)

                    current_chunk.clear()
                    current_size = 0
                    chunk_start = node_start

                if not current_chunk:
                    chunk_start = node_start

                current_chunk.append(node_code)
                current_size += len(node_code) + 1

            if current_chunk:
                save_chunk(len(lines))

            return chunks

        except SyntaxError:
            pass

    # HTML CHUNKING

    if extension in [".html", ".htm"]:

        html_chunks = chunk_html(
            file_name,
            content,
            chunk_size,
            overlap
        )

        if html_chunks:
            return html_chunks

    # GENERAL TEXT / CODE CHUNKING

    parts = split_large_block(
        lines,
        1,
        chunk_size,
        overlap
    )

    for part in parts:

        chunks.append({
            "chunk_id": len(chunks) + 1,
            "file_name": file_name,
            "chunk_type": "Text / Code",
            "start_line": part["start_line"],
            "end_line": part["end_line"],
            "content": part["content"]
        })

    return chunks