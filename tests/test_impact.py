import pytest
import networkx as nx

from graph.change_impact_analyzer import analyze_change_impact


@pytest.fixture
def sample_graph():
    graph = nx.DiGraph()

    graph.add_edges_from([
        ("main.py", "utils.py"),
        ("main.py", "database.py"),
        ("api.py", "main.py"),
        ("dashboard.py", "api.py"),
        ("test_main.py", "main.py")
    ])

    return graph


def test_change_impact_analysis_structure(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert isinstance(result, dict)

    expected_keys = {
        "status",
        "target_file",
        "direct_dependencies",
        "direct_dependents",
        "affected_files",
        "testing_suggestions"
    }

    assert set(result.keys()) == expected_keys


def test_analysis_status(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert result["status"] == "Analysis completed"


def test_target_file_is_preserved(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert result["target_file"] == "main.py"


def test_direct_dependencies_detection(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert set(result["direct_dependencies"]) == {
        "utils.py",
        "database.py"
    }


def test_direct_dependents_detection(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert set(result["direct_dependents"]) == {
        "api.py",
        "test_main.py"
    }


def test_affected_files_detection(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert set(result["affected_files"]) == {
        "api.py",
        "dashboard.py",
        "test_main.py"
    }


def test_testing_suggestions_include_target_file(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert "Test the modified file: main.py" in result["testing_suggestions"]


def test_testing_suggestions_include_direct_dependents(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    suggestions = result["testing_suggestions"]

    assert any("api.py" in item for item in suggestions)
    assert any("test_main.py" in item for item in suggestions)


def test_testing_suggestions_include_regression_testing(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    suggestions = result["testing_suggestions"]

    assert any("dashboard.py" in item for item in suggestions)


def test_missing_file_handling(sample_graph):
    result = analyze_change_impact(sample_graph, "missing.py")

    assert result["status"] == "File not found"
    assert result["target_file"] == "missing.py"
    assert result["direct_dependencies"] == []
    assert result["direct_dependents"] == []
    assert result["affected_files"] == []
    assert result["testing_suggestions"] == []


def test_isolated_file_analysis():
    graph = nx.DiGraph()
    graph.add_node("standalone.py")

    result = analyze_change_impact(graph, "standalone.py")

    assert result["direct_dependencies"] == []
    assert result["direct_dependents"] == []
    assert result["affected_files"] == []

    assert (
        "Verify that the modified file works independently."
        in result["testing_suggestions"]
    )


def test_file_with_dependencies_but_no_dependents():
    graph = nx.DiGraph()
    graph.add_edge("main.py", "utils.py")

    result = analyze_change_impact(graph, "main.py")

    assert result["direct_dependencies"] == ["utils.py"]
    assert result["direct_dependents"] == []
    assert result["affected_files"] == []


def test_file_with_dependents_but_no_dependencies():
    graph = nx.DiGraph()
    graph.add_edge("api.py", "main.py")

    result = analyze_change_impact(graph, "main.py")

    assert result["direct_dependencies"] == []
    assert result["direct_dependents"] == ["api.py"]
    assert result["affected_files"] == ["api.py"]


def test_empty_graph_handling():
    graph = nx.DiGraph()

    result = analyze_change_impact(graph, "main.py")

    assert result["status"] == "File not found"
    assert result["affected_files"] == []


def test_testing_suggestions_are_returned_as_list(sample_graph):
    result = analyze_change_impact(sample_graph, "main.py")

    assert isinstance(result["testing_suggestions"], list)
    assert len(result["testing_suggestions"]) > 0