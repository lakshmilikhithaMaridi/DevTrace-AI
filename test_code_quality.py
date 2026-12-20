import pytest

from processing.code_quality import analyze_code_quality


sample_code = """
import os
import math

def calculate(a, b):
    return a + b

def calculate(x, y):
    return x * y

def check_number(num):
    if num > 0:
        print("Positive")
"""


def test_code_quality_analysis():
    result = analyze_code_quality(sample_code)

    assert isinstance(result, dict)
    assert len(result) == 5

    expected_keys = {
        "unused_imports",
        "duplicate_functions",
        "long_functions",
        "missing_docstrings",
        "errors"
    }

    assert set(result.keys()) == expected_keys


def test_unused_import_detection():
    result = analyze_code_quality(sample_code)

    assert "os" in result["unused_imports"]
    assert "math" in result["unused_imports"]


def test_used_import_is_not_reported():
    code = """
import math

def calculate(value):
    return math.sqrt(value)
"""

    result = analyze_code_quality(code)

    assert "math" not in result["unused_imports"]


def test_duplicate_function_detection():
    result = analyze_code_quality(sample_code)

    assert "calculate" in result["duplicate_functions"]


def test_unique_functions_are_not_duplicates():
    code = """
def first():
    return 1

def second():
    return 2
"""

    result = analyze_code_quality(code)

    assert result["duplicate_functions"] == []


def test_missing_docstring_detection():
    result = analyze_code_quality(sample_code)

    missing_functions = [
        item["name"]
        for item in result["missing_docstrings"]
    ]

    assert "calculate" in missing_functions
    assert "check_number" in missing_functions


def test_documented_function_is_not_reported():
    code = '''
def calculate(a, b):
    """Add two numbers."""
    return a + b
'''

    result = analyze_code_quality(code)

    assert result["missing_docstrings"] == []


def test_long_function_detection():
    long_function_code = (
        "def long_function():\n"
        + "\n".join(["    value = 1"] * 30)
    )

    result = analyze_code_quality(long_function_code)

    assert len(result["long_functions"]) == 1
    assert result["long_functions"][0]["name"] == "long_function"
    assert result["long_functions"][0]["lines"] == 31
    assert result["long_functions"][0]["line"] == 1


def test_custom_function_length_limit():
    code = """
def calculate():
    value = 10
    return value
"""

    result = analyze_code_quality(code, max_function_lines=2)

    assert len(result["long_functions"]) == 1


def test_function_at_length_limit_is_not_long():
    code = """
def calculate():
    value = 10
    return value
"""

    result = analyze_code_quality(code, max_function_lines=4)

    assert result["long_functions"] == []


def test_syntax_error_detection():
    invalid_code = """
def calculate(
    return 10
"""

    result = analyze_code_quality(invalid_code)

    assert len(result["errors"]) > 0
    assert result["unused_imports"] == []
    assert result["duplicate_functions"] == []


def test_empty_code_input():
    result = analyze_code_quality("")

    assert result["errors"] == []
    assert result["unused_imports"] == []
    assert result["duplicate_functions"] == []
    assert result["long_functions"] == []
    assert result["missing_docstrings"] == []


def test_clean_code_has_no_quality_issues():
    code = '''
def greet(name):
    """Return a greeting."""
    return "Hello " + name
'''

    result = analyze_code_quality(code)

    assert all(value == [] for value in result.values())


def test_async_function_analysis():
    code = """
async def fetch_data():
    return 10
"""

    result = analyze_code_quality(code)

    assert {
        "name": "fetch_data",
        "line": 2
    } in result["missing_docstrings"]


def test_import_from_detection():
    code = """
from math import sqrt

def calculate(value):
    return value
"""

    result = analyze_code_quality(code)

    assert "sqrt" in result["unused_imports"]


def test_invalid_input_type():
    with pytest.raises((TypeError, SyntaxError)):
        analyze_code_quality(None)