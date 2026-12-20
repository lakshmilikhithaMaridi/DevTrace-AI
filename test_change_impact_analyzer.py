from graph.dependency_analyzer import build_dependency_graph
from graph.change_impact_analyzer import analyze_change_impact


def create_sample_project():

    return [
        {
            "file_name": "main.py",
            "content": """
import utils
from database import connect
"""
        },
        {
            "file_name": "utils.py",
            "content": """
def greet():
    print("Hello")
"""
        },
        {
            "file_name": "database.py",
            "content": """
def connect():
    print("Connected")
"""
        }
    ]


def test_change_impact_analysis():

    project_files = create_sample_project()

    graph = build_dependency_graph(project_files)

    result = analyze_change_impact(
        graph,
        "utils.py"
    )

    assert result is not None
    assert isinstance(result, dict)


def test_target_file_identification():

    project_files = create_sample_project()

    graph = build_dependency_graph(project_files)

    result = analyze_change_impact(
        graph,
        "utils.py"
    )

    assert result["target_file"] == "utils.py"


def test_change_impact_result_structure():

    project_files = create_sample_project()

    graph = build_dependency_graph(project_files)

    result = analyze_change_impact(
        graph,
        "utils.py"
    )

    assert "status" in result
    assert "target_file" in result
    assert "direct_dependencies" in result
    assert "direct_dependents" in result
    assert "affected_files" in result
    assert "testing_suggestions" in result


def test_testing_suggestions():

    project_files = create_sample_project()

    graph = build_dependency_graph(project_files)

    result = analyze_change_impact(
        graph,
        "utils.py"
    )

    assert isinstance(result["testing_suggestions"], list)