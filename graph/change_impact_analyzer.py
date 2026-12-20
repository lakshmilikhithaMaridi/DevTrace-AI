import networkx as nx


# --------------------------------------------------
# CHANGE IMPACT ANALYSIS
# --------------------------------------------------

def analyze_change_impact(graph, target_file):

    if target_file not in graph:
        return {
            "status": "File not found",
            "target_file": target_file,
            "direct_dependencies": [],
            "direct_dependents": [],
            "affected_files": [],
            "testing_suggestions": []
        }

    # Files directly used by the selected file

    direct_dependencies = list(
        graph.successors(target_file)
    )

    # Files that directly depend on the selected file

    direct_dependents = list(
        graph.predecessors(target_file)
    )

    # All files that may be affected by changing this file

    affected_files = list(
        nx.ancestors(graph, target_file)
    )

    testing_suggestions = []

    testing_suggestions.append(
        f"Test the modified file: {target_file}"
    )

    for file_name in direct_dependents:

        testing_suggestions.append(
            f"Test {file_name} because it directly depends on {target_file}"
        )

    for file_name in affected_files:

        if file_name not in direct_dependents:

            testing_suggestions.append(
                f"Perform regression testing for {file_name}"
            )

    if not direct_dependencies:

        testing_suggestions.append(
            "Verify that the modified file works independently."
        )

    return {
        "status": "Analysis completed",
        "target_file": target_file,
        "direct_dependencies": direct_dependencies,
        "direct_dependents": direct_dependents,
        "affected_files": affected_files,
        "testing_suggestions": testing_suggestions
    }