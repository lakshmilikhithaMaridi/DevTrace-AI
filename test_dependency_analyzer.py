import pytest

from graph.dependency_analyzer import (
    build_dependency_graph,
    get_dependency_summary
)


@pytest.fixture
def project_files():
    return [
        {
            "file_name": "main.py",
            "content": """
import utils
from database import connect

def main():
    utils.greet()
    connect()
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
    print("Database connected")
"""
        }
    ]


def test_dependency_graph_creation(project_files):
    graph = build_dependency_graph(project_files)

    assert graph is not None
    assert graph.number_of_nodes() == 3


def test_project_files_identification(project_files):
    graph = build_dependency_graph(project_files)

    assert "main.py" in graph.nodes
    assert "utils.py" in graph.nodes
    assert "database.py" in graph.nodes


def test_dependency_edges(project_files):
    graph = build_dependency_graph(project_files)

    assert graph.has_edge("main.py", "utils.py")
    assert graph.has_edge("main.py", "database.py")


def test_dependency_summary_structure(project_files):
    graph = build_dependency_graph(project_files)
    summary = get_dependency_summary(graph)

    assert isinstance(summary, dict)
    assert "total_files" in summary
    assert "total_dependencies" in summary
    assert "files" in summary


def test_dependencies_and_dependents(project_files):
    graph = build_dependency_graph(project_files)
    summary = get_dependency_summary(graph)

    assert summary["files"]["main.py"]["dependencies"] == [
        "utils.py",
        "database.py"
    ]

    assert summary["files"]["utils.py"]["dependents"] == [
        "main.py"
    ]

    assert summary["files"]["database.py"]["dependents"] == [
        "main.py"
    ]


def test_unsupported_file_filtering():
    files = [
        {
            "file_name": "main.py",
            "content": "print('Hello')"
        },
        {
            "file_name": "notes.txt",
            "content": "This is a text file"
        }
    ]

    graph = build_dependency_graph(files)

    assert "main.py" in graph.nodes
    assert "notes.txt" not in graph.nodes
    assert graph.number_of_nodes() == 1