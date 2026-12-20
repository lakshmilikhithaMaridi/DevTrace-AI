import ast


def analyze_code_metrics(code):

    lines = code.splitlines()

    total_lines = len(lines)
    blank_lines = 0
    comment_lines = 0
    code_lines = 0

    for line in lines:
        stripped = line.strip()

        if not stripped:
            blank_lines += 1

        elif stripped.startswith("#"):
            comment_lines += 1

        else:
            code_lines += 1

    # Cyclomatic Complexity
    try:
        tree = ast.parse(code)

        complexity = 1

        for node in ast.walk(tree):
            if isinstance(node, (
                ast.If,
                ast.For,
                ast.While,
                ast.And,
                ast.Or,
                ast.ExceptHandler
            )):
                complexity += 1

    except SyntaxError:
        complexity = None

    return {
        "total_lines": total_lines,
        "code_lines": code_lines,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines,
        "cyclomatic_complexity": complexity
    }