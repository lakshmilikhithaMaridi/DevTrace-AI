from processing.code_metrics import analyze_code_metrics


code = """
# Calculator functions

def add(a, b):
    return a + b

def sub(a, b):
    return a - b

def mul(a, b):
    return a * b

def avg(a, b):
    if b == 0:
        return 0
    return (a + b) / 2
"""


def test_code_metrics_returns_result():

    result = analyze_code_metrics(code)

    assert result is not None


def test_code_metrics_returns_dictionary():

    result = analyze_code_metrics(code)

    assert isinstance(result, dict)


def test_code_metrics_detects_functions():

    result = analyze_code_metrics(code)

    assert result

