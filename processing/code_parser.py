import ast
from pathlib import Path

from tree_sitter import Parser
from tree_sitter_language_pack import get_language


# --------------------------------------------------
# LANGUAGE CONFIGURATION
# --------------------------------------------------

LANGUAGE_MAP = {
    ".java": "java",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
}


# --------------------------------------------------
# EMPTY PARSER RESULT
# --------------------------------------------------

def create_empty_result(language):

    return {
        "language": language,
        "functions": [],
        "nested_functions": [],
        "methods": [],
        "classes": [],
        "structs": [],
        "interfaces": [],
        "enums": [],
        "imports": [],
        "success": False,
        "error": None
    }


# --------------------------------------------------
# PYTHON AST PARSER
# --------------------------------------------------

def parse_python_code(code: str) -> dict:

    try:

        tree = ast.parse(code)

        functions = []
        nested_functions = []
        methods = []
        classes = []
        imports = []

        def traverse(node, inside_class=False, function_depth=0):

            if isinstance(node, ast.ClassDef):

                classes.append({
                    "name": node.name,
                    "line": node.lineno,
                    "type": "class"
                })

                for child in node.body:

                    traverse(
                        child,
                        inside_class=True,
                        function_depth=0
                    )

            elif isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):

                item = {
                    "name": node.name,
                    "line": node.lineno,
                    "type": "function"
                }

                if function_depth > 0:

                    item["type"] = "nested_function"
                    nested_functions.append(item)

                elif inside_class:

                    item["type"] = "method"
                    methods.append(item)

                else:

                    functions.append(item)

                for child in node.body:

                    traverse(
                        child,
                        inside_class=inside_class,
                        function_depth=function_depth + 1
                    )

            elif isinstance(node, ast.Import):

                for name in node.names:
                    imports.append(name.name)

            elif isinstance(node, ast.ImportFrom):

                imports.append(node.module or "")

            else:

                for child in ast.iter_child_nodes(node):

                    traverse(
                        child,
                        inside_class=inside_class,
                        function_depth=function_depth
                    )

        traverse(tree)

        return {
            "language": "Python",
            "functions": functions,
            "nested_functions": nested_functions,
            "methods": methods,
            "classes": classes,
            "structs": [],
            "interfaces": [],
            "enums": [],
            "imports": sorted(set(imports)),
            "success": True,
            "error": None
        }

    except SyntaxError as error:

        result = create_empty_result("Python")
        result["error"] = str(error)

        return result


# --------------------------------------------------
# TREE-SITTER NODE NAME EXTRACTION
# --------------------------------------------------

def get_node_name(node, source_code: bytes, parent=None):

    name_node = node.child_by_field_name("name")

    if name_node is not None:

        return source_code[
            name_node.start_byte:name_node.end_byte
        ].decode("utf-8", errors="replace")

    # Handle arrow functions and assigned functions

    if parent is not None:

        if parent.type == "variable_declarator":

            name_node = parent.child_by_field_name("name")

            if name_node is not None:

                return source_code[
                    name_node.start_byte:name_node.end_byte
                ].decode("utf-8", errors="replace")

        # Handle assignment expressions

        if parent.type == "assignment_expression":

            left_node = parent.child_by_field_name("left")

            if left_node is not None:

                return source_code[
                    left_node.start_byte:left_node.end_byte
                ].decode("utf-8", errors="replace")

    # Handle nested function declarators in C and C++

    declarator_node = node.child_by_field_name("declarator")

    while declarator_node is not None:

        if declarator_node.type in {
            "identifier",
            "field_identifier",
            "type_identifier"
        }:

            return source_code[
                declarator_node.start_byte:declarator_node.end_byte
            ].decode("utf-8", errors="replace")

        declarator_node = declarator_node.child_by_field_name(
            "declarator"
        )

    return node.type


# --------------------------------------------------
# TREE-SITTER PARSER
# --------------------------------------------------

def parse_tree_sitter_code(code: str, language: str) -> dict:

    try:

        language_object = get_language(language)

        parser = Parser(language_object)

        source_code = code.encode("utf-8")

        tree = parser.parse(source_code)

        root = tree.root_node

        functions = []
        nested_functions = []
        methods = []
        classes = []
        structs = []
        interfaces = []
        enums = []
        imports = []

        # ------------------------------------------
        # NODE TYPES
        # ------------------------------------------

        function_types = {
            "function_declaration",
            "function_definition",
            "function_item",
            "function_expression",
            "arrow_function"
        }

        method_types = {
            "method_declaration",
            "method_definition",
            "constructor_declaration"
        }

        class_types = {
            "class_declaration",
            "class_definition",
            "class_specifier"
        }

        struct_types = {
            "struct_specifier",
            "struct_declaration"
        }

        interface_types = {
            "interface_declaration",
            "trait_item"
        }

        enum_types = {
            "enum_declaration",
            "enum_specifier"
        }

        import_types = {
            "import_statement",
            "import_declaration",
            "import_from_statement",
            "use_declaration",
            "preproc_include",
            "package_declaration"
        }

        # ------------------------------------------
        # RECURSIVE NODE TRAVERSAL
        # ------------------------------------------

        def traverse(node, inside_class=False, parent=None):

            node_type = node.type

            # --------------------------------------
            # CLASSES
            # --------------------------------------

            if node_type in class_types:

                classes.append({
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "class"
                })

            # --------------------------------------
            # STRUCTS
            # --------------------------------------

            elif node_type in struct_types:

                structs.append({
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "struct"
                })

            # --------------------------------------
            # INTERFACES
            # --------------------------------------

            elif node_type in interface_types:

                interfaces.append({
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "interface"
                })

            # --------------------------------------
            # ENUMS
            # --------------------------------------

            elif node_type in enum_types:

                enums.append({
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "enum"
                })

            # --------------------------------------
            # METHODS
            # --------------------------------------

            elif node_type in method_types:

                methods.append({
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "method"
                })

            # --------------------------------------
            # FUNCTIONS
            # --------------------------------------

            elif node_type in function_types:

                item = {
                    "name": get_node_name(
                        node,
                        source_code,
                        parent
                    ),
                    "line": node.start_point.row + 1,
                    "type": "function"
                }

                if inside_class:

                    item["type"] = "method"
                    methods.append(item)

                else:

                    functions.append(item)

            # --------------------------------------
            # IMPORTS
            # --------------------------------------

            elif node_type in import_types:

                import_text = source_code[
                    node.start_byte:node.end_byte
                ].decode("utf-8", errors="replace")

                imports.append(import_text.strip())

            # --------------------------------------
            # CHILD NODE TRAVERSAL
            # --------------------------------------

            current_inside_class = (
                inside_class or node_type in class_types
            )

            for child in node.named_children:

                traverse(
                    child,
                    current_inside_class,
                    node
                )

        traverse(root)

        # ------------------------------------------
        # FINAL RESULT
        # ------------------------------------------

        return {
            "language": language,
            "functions": functions,
            "nested_functions": nested_functions,
            "methods": methods,
            "classes": classes,
            "structs": structs,
            "interfaces": interfaces,
            "enums": enums,
            "imports": imports,
            "success": not root.has_error,
            "error": (
                None if not root.has_error
                else "Syntax errors detected."
            )
        }

    except Exception as error:

        result = create_empty_result(language)
        result["error"] = str(error)

        return result


# --------------------------------------------------
# MAIN CODE PARSER
# --------------------------------------------------

def parse_code(file_name: str, code: str) -> dict:

    extension = Path(file_name).suffix.lower()

    if extension == ".py":

        return parse_python_code(code)

    language = LANGUAGE_MAP.get(extension)

    if language:

        return parse_tree_sitter_code(code, language)

    result = create_empty_result("Unknown")

    result["error"] = "Unsupported programming language."

    return result