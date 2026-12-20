import ast
from collections import Counter


def analyze_code_quality(code, max_function_lines=30):

    results = {
        "unused_imports": [],
        "duplicate_functions": [],
        "long_functions": [],
        "missing_docstrings": [],
        "errors": []
    }

    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        results["errors"].append(str(error))
        return results

    imported_names = []
    used_names = set()
    function_names = []

    for node in ast.walk(tree):

        # Detect imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.asname or alias.name.split(".")[0]
                imported_names.append(name)

        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                name = alias.asname or alias.name
                imported_names.append(name)

        # Detect variable and function references
        elif isinstance(node, ast.Name):
            used_names.add(node.id)

        # Detect functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

            function_names.append(node.name)

            start_line = node.lineno
            end_line = node.end_lineno

            function_length = end_line - start_line + 1

            if function_length > max_function_lines:
                results["long_functions"].append({
                    "name": node.name,
                    "lines": function_length,
                    "line": start_line
                })

            if ast.get_docstring(node) is None:
                results["missing_docstrings"].append({
                    "name": node.name,
                    "line": start_line
                })

    # Find unused imports
    for name in imported_names:
        if name not in used_names:
            results["unused_imports"].append(name)

    # Find duplicate functions
    function_counts = Counter(function_names)

    for name, count in function_counts.items():
        if count > 1:
            results["duplicate_functions"].append(name)

    return results