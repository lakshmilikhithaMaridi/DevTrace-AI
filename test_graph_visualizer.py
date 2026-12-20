import os

from graph.dependency_analyzer import build_dependency_graph
from graph.graph_visualizer import create_dependency_visualization


project_files = [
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


def test_dependency_visualization_creation():

    graph = build_dependency_graph(project_files)

    html_file = create_dependency_visualization(graph)

    assert html_file is not None
    assert os.path.exists(html_file)


def test_dependency_visualization_file_size():

    graph = build_dependency_graph(project_files)

    html_file = create_dependency_visualization(graph)

    assert html_file is not None
    assert os.path.getsize(html_file) > 0