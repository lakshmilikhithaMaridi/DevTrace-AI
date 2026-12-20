import ast
import re
import posixpath
from pathlib import Path

import networkx as nx


# --------------------------------------------------
# SUPPORTED CODE FILES
# --------------------------------------------------

SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".html", ".htm", ".css",
    ".java", ".c", ".cpp", ".h", ".hpp",
    ".go", ".php", ".rb"
}


# --------------------------------------------------
# PYTHON IMPORT EXTRACTION
# --------------------------------------------------

def extract_python_imports(content):

    imports = []

    try:
        tree = ast.parse(content)

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for alias in node.names:
                    imports.append(alias.name)

            elif isinstance(node, ast.ImportFrom):

                if node.module:
                    imports.append(node.module)

    except SyntaxError:
        pass

    return imports


# --------------------------------------------------
# HTML DEPENDENCY EXTRACTION
# --------------------------------------------------

def extract_html_imports(content):

    imports = []

    # JavaScript references

    script_pattern = r'<script\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']'

    # CSS references

    css_pattern = (
        r'<link\b(?=[^>]*\brel\s*=\s*["\']stylesheet["\'])'
        r'[^>]*\bhref\s*=\s*["\']([^"\']+)["\']'
    )

    imports.extend(re.findall(script_pattern, content, re.IGNORECASE))
    imports.extend(re.findall(css_pattern, content, re.IGNORECASE))

    return imports


# --------------------------------------------------
# GENERAL IMPORT EXTRACTION
# --------------------------------------------------

def extract_general_imports(content, extension):

    imports = []

    patterns = {

        ".js": [
            r"""import\s+.*?\s+from\s+['"](.+?)['"]""",
            r"""import\s*['"](.+?)['"]""",
            r"""require\(['"](.+?)['"]\)"""
        ],

        ".jsx": [
            r"""import\s+.*?\s+from\s+['"](.+?)['"]""",
            r"""require\(['"](.+?)['"]\)"""
        ],

        ".ts": [
            r"""import\s+.*?\s+from\s+['"](.+?)['"]""",
            r"""import\s*['"](.+?)['"]"""
        ],

        ".tsx": [
            r"""import\s+.*?\s+from\s+['"](.+?)['"]"""
        ],

        ".java": [
            r"import\s+(?:static\s+)?([\w.]+)\s*;"
        ],

        ".c": [
            r'#include\s*[<"]([^">]+)[">]'
        ],

        ".cpp": [
            r'#include\s*[<"]([^">]+)[">]'
        ],

        ".h": [
            r'#include\s*[<"]([^">]+)[">]'
        ],

        ".hpp": [
            r'#include\s*[<"]([^">]+)[">]'
        ],

        ".go": [
            r'import\s+"([^"]+)"'
        ],

        ".php": [
            r"""(?:include|require)(?:_once)?\s*\(?['"](.+?)['"]"""
        ],

        ".rb": [
            r"""require\s+['"](.+?)['"]"""
        ],

        ".css": [
            r"""@import\s+(?:url\()?['"]?([^'")\s;]+)"""
        ]
    }

    for pattern in patterns.get(extension, []):

        matches = re.findall(pattern, content)

        for match in matches:

            if match not in imports:
                imports.append(match)

    return imports


# --------------------------------------------------
# IMPORT EXTRACTION ROUTER
# --------------------------------------------------

def extract_imports(file_name, content):

    extension = Path(file_name).suffix.lower()

    if extension == ".py":
        return extract_python_imports(content)

    if extension in [".html", ".htm"]:
        return extract_html_imports(content)

    return extract_general_imports(content, extension)


# --------------------------------------------------
# FILE RESOLUTION
# --------------------------------------------------

def resolve_import(import_name, source_file, file_lookup):

    import_name = import_name.replace("\\", "/").strip()

    # Ignore external URLs and non-file references

    if (
        import_name.startswith(("http://", "https://", "//", "data:"))
        or import_name.startswith("#")
    ):
        return None

    # Remove query strings and fragments

    import_name = import_name.split("?")[0].split("#")[0]

    if not import_name:
        return None

    source_directory = posixpath.dirname(source_file)

    candidates = []

    # Resolve relative paths

    if import_name.startswith("."):

        relative_path = posixpath.normpath(
            posixpath.join(source_directory, import_name)
        )

        candidates.append(relative_path)

    else:

        candidates.append(
            posixpath.normpath(
                posixpath.join(source_directory, import_name)
            )
        )

        candidates.append(
            posixpath.normpath(import_name)
        )

    extensions = [
        ".py", ".js", ".jsx", ".ts", ".tsx",
        ".html", ".htm", ".css",
        ".java", ".c", ".cpp", ".h", ".hpp",
        ".go", ".php", ".rb"
    ]

    for candidate in candidates:

        if candidate in file_lookup:
            return candidate

        candidate_path = Path(candidate)

        if not candidate_path.suffix:

            for extension in extensions:

                possible_path = candidate + extension

                if possible_path in file_lookup:
                    return possible_path

        # Match files by suffix

        for existing_file in file_lookup:

            if existing_file.endswith("/" + candidate):
                return existing_file

    # Fallback: match module or filename

    module_name = import_name.split(".")[-1].split("/")[-1]

    for existing_file in file_lookup:

        if Path(existing_file).stem == module_name:
            return existing_file

    return None


# --------------------------------------------------
# BUILD DEPENDENCY GRAPH
# --------------------------------------------------

def build_dependency_graph(project_files):

    graph = nx.DiGraph()

    file_lookup = {}

    valid_files = []

    # Register supported code files only

    for file_data in project_files:

        file_name = file_data.get("file_name")
        content = file_data.get("content", "")

        if not file_name or not content:
            continue

        normalized_name = file_name.replace("\\", "/")

        extension = Path(normalized_name).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            continue

        file_lookup[normalized_name] = content

        valid_files.append({
            "file_name": normalized_name,
            "content": content
        })

        graph.add_node(normalized_name)

    # Extract and resolve dependencies

    for file_data in valid_files:

        source_file = file_data["file_name"]
        content = file_data["content"]

        imports = extract_imports(source_file, content)

        for import_name in imports:

            dependency = resolve_import(
                import_name,
                source_file,
                file_lookup
            )

            if dependency and dependency != source_file:

                graph.add_edge(
                    source_file,
                    dependency,
                    import_name=import_name
                )

    return graph


# --------------------------------------------------
# DEPENDENCY SUMMARY
# --------------------------------------------------

def get_dependency_summary(graph):

    summary = {}

    for file_name in graph.nodes:

        summary[file_name] = {

            "dependencies": list(graph.successors(file_name)),

            "dependents": list(graph.predecessors(file_name)),

            "dependency_count": graph.out_degree(file_name),

            "dependent_count": graph.in_degree(file_name)
        }

    return {

        "total_files": graph.number_of_nodes(),

        "total_dependencies": graph.number_of_edges(),

        "files": summary
    }