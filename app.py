import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DevTrace AI",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# GLOBAL PROFESSIONAL UI
# --------------------------------------------------

st.markdown(
    """
    <style>
    /* Blend Streamlit's native top toolbar into the application */
    [data-testid="stHeader"] {
        height: 2.65rem !important;
        min-height: 2.65rem !important;
        background: rgba(11, 18, 32, 0.96) !important;
        border-bottom: 1px solid rgba(148, 163, 184, 0.14);
        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.10);
    }
    [data-testid="stHeader"] [data-testid="stToolbar"] {
        height: 2.65rem !important;
        min-height: 2.65rem !important;
        align-items: center !important;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 1.25rem !important;
    }
    [data-testid="stToolbar"] {
        background: transparent !important;
    }
    [data-testid="stAppDeployButton"] {
        background: rgba(37, 99, 235, 0.16) !important;
        color: #bfdbfe !important;
        border: 1px solid rgba(96, 165, 250, 0.35) !important;
        border-radius: 9px !important;
        padding: 0.25rem 0.7rem !important;
        margin-right: 0.35rem;
    }
    [data-testid="stAppDeployButton"]:hover {
        background: rgba(37, 99, 235, 0.28) !important;
        border-color: rgba(96, 165, 250, 0.7) !important;
    }
    [data-testid="stHeader"] [data-testid="stToolbar"] button {
        color: #cbd5e1 !important;
    }
        .stApp {
        background: linear-gradient(135deg, #0b1220 0%, #101a2d 48%, #0b1220 100%);
        color: #e8eefc;
    }
    [data-testid="stSidebar"] {
        background: #0a1020;
        border-right: 1px solid rgba(148, 163, 184, .16);
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label { color: #e2e8f0; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
    h1, h2, h3 { letter-spacing: -0.035em; }
    [data-testid="stMetric"] {
        background: rgba(30, 41, 59, .72);
        border: 1px solid rgba(148, 163, 184, .2);
        border-radius: 16px;
        padding: 16px 18px;
    }
    [data-testid="stMetricLabel"] { color: #a8b6cc; }
    [data-testid="stMetricValue"] { color: #f8fafc; }
    div.stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(96, 165, 250, .45);
        font-weight: 600;
        transition: all .2s ease;
    }
    div.stButton > button:hover {
        border-color: #60a5fa;
        color: #bfdbfe;
        transform: translateY(-1px);
    }
    div[data-testid="stExpander"] {
        border: 1px solid rgba(148, 163, 184, .2);
        border-radius: 12px;
        background: rgba(15, 23, 42, .42);
    }
    .devtrace-hero {
        padding: 2.2rem 2.4rem;
        border-radius: 24px;
        border: 1px solid rgba(96, 165, 250, .3);
        background: radial-gradient(circle at 85% 15%, rgba(59,130,246,.24), transparent 32%),
                    linear-gradient(120deg, rgba(30,41,59,.96), rgba(15,23,42,.92));
        margin-bottom: 1.3rem;
    }
    .devtrace-kicker {
        color: #93c5fd;
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .16em;
        text-transform: uppercase;
        margin-bottom: .7rem;
    }
    .devtrace-title {
        color: #f8fafc;
        font-size: clamp(2.2rem, 5vw, 3.6rem);
        line-height: 1.05;
        font-weight: 850;
        letter-spacing: -.055em;
        margin: 0;
    }
    .devtrace-subtitle {
        color: #cbd5e1;
        font-size: 1.12rem;
        line-height: 1.65;
        max-width: 850px;
        margin-top: 1rem;
    }
    .devtrace-pill {
        display: inline-block;
        padding: .38rem .75rem;
        margin: .35rem .35rem 0 0;
        border: 1px solid rgba(147,197,253,.32);
        border-radius: 999px;
        color: #dbeafe;
        background: rgba(37,99,235,.13);
        font-size: .82rem;
        font-weight: 600;
    }
    .devtrace-card {
        height: 100%;
        min-height: 160px;
        padding: 1.15rem 1.2rem;
        border-radius: 16px;
        border: 1px solid rgba(148,163,184,.2);
        background: rgba(30,41,59,.58);
    }
    .devtrace-card h3 { color: #f1f5f9; font-size: 1.05rem; margin-bottom: .5rem; }
    .devtrace-card p { color: #b9c7da; font-size: .92rem; line-height: 1.55; }
    .devtrace-section-label {
        color: #93c5fd;
        font-size: .76rem;
        letter-spacing: .14em;
        font-weight: 800;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }
    .devtrace-footer {
        color: #94a3b8;
        font-size: .82rem;
        text-align: center;
        padding: 1rem 0 .3rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "project_files" not in st.session_state:
    st.session_state.project_files = []

if "project_name" not in st.session_state:
    st.session_state.project_name = "My Project"

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def add_files(new_files, replace=False):

    from ingestion.file_classifier import classify_file
    from processing.project_indexer import index_project_files
    from retrieval.vector_store import clear_vector_store

    current_files = list(st.session_state.project_files)

    candidate_files = [] if replace else current_files.copy()

    existing_names = {
        item.get("file_name")
        for item in candidate_files
        if isinstance(item, dict)
    }

    valid_new_files = []

    for original_file in new_files or []:

        if not isinstance(original_file, dict):
            continue

        file_data = original_file.copy()
        file_name = file_data.get("file_name")

        if not file_name or file_data.get("error"):
            continue

        classification = classify_file(file_name)

        if not file_data.get("category"):
            file_data["category"] = classification.get("category")

        if not file_data.get("language"):
            file_data["language"] = classification.get("language")

        if file_name in existing_names:
            continue

        candidate_files.append(file_data)
        valid_new_files.append(file_data)

        existing_names.add(file_name)

    if not candidate_files:

        st.warning("No valid project files were available to index.")
        return False

    if not replace and not valid_new_files:

        st.info("No new files were added. The project is unchanged.")
        return False

    try:

        with st.spinner("Indexing project for AI-powered search..."):

            # For incremental uploads, embed only the newly added files.
            # Full re-indexing is needed only when replacing the project.
            files_to_index = candidate_files if replace else valid_new_files

            result = index_project_files(
                files_to_index,
                clear_existing=replace
            )

        if not isinstance(result, dict):

            raise RuntimeError(
                "The project indexer returned an invalid result."
            )

        if result.get("status") != "Project indexed successfully!":

            raise RuntimeError(
                result.get("status")
                or "Project indexing did not complete successfully."
            )

        st.session_state.project_files = candidate_files

        if replace:

            st.session_state.chat_history = []
            st.session_state.analysis_results = {}

        st.success("Project indexed successfully!")

        st.info(
            f"Files Processed: {result.get('processed_files', 0)} | "
            f"Chunks Generated: {result.get('total_chunks', 0)} | "
            f"Vectors Stored: {result.get('stored_chunks', 0)}"
        )

        indexing_errors = result.get("errors") or []

        if indexing_errors:

            with st.expander("View files that could not be indexed"):

                st.write(indexing_errors)

        return True

    except Exception as error:

        st.error(f"Project indexing failed: {error}")

        try:

            # Incremental indexing never clears the existing collection,
            # so the previous index does not need to be rebuilt on failure.
            if replace:

                if current_files:

                    with st.spinner(
                        "Restoring the previous project index..."
                    ):

                        rollback_result = index_project_files(
                            current_files,
                            clear_existing=True
                        )

                    if (
                        isinstance(rollback_result, dict)
                        and rollback_result.get("status")
                        == "Project indexed successfully!"
                    ):

                        st.warning(
                            "The previous project and its search index were restored."
                        )

                    else:

                        st.error(
                            "The previous project is loaded, "
                            "but its search index could not be restored."
                        )

                else:

                    clear_vector_store()

        except Exception as rollback_error:

            st.error(
                f"Could not restore the previous search index: "
                f"{rollback_error}"
            )

        return False


# --------------------------------------------------
# PROJECT SUMMARY
# --------------------------------------------------

def display_project_summary():

    files = st.session_state.project_files

    if not files:

        st.info("Upload files to start analyzing your project.")
        return

    import pandas as pd

    from processing.language_detector import get_language_statistics

    total_files = len(files)

    source_files = [
        item for item in files
        if item.get("category") == "Source Code"
    ]

    documentation = sum(
        1 for item in files
        if item.get("category") == "Documentation"
    )

    configurations = sum(
        1 for item in files
        if item.get("category") == "Configuration"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Files", total_files)
    col2.metric("Source Code", len(source_files))
    col3.metric("Documentation", documentation)
    col4.metric("Configuration", configurations)

    st.subheader("Project File Explorer")

    table_data = [
        {
            "File Name": item.get("file_name", "Unknown"),
            "Category": item.get("category", "Unknown"),
            "Language": item.get("language") or "N/A",
            "Status": "Loaded"
        }
        for item in files
    ]

    st.dataframe(
        pd.DataFrame(table_data),
        width="stretch",
        hide_index=True
    )

    st.subheader("Programming Language Statistics")

    statistics = get_language_statistics(source_files)

    if statistics:
        st.json(statistics)

    else:
        st.info("No programming language statistics available.")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🔍 DevTrace AI")

st.sidebar.caption(
    "Intelligent Multi-Language Codebase Understanding"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Project",
        "Project Explorer",
        "Dependency Analysis",
        "AI Code Assistant"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Generative AI Project")
st.sidebar.caption("Powered by RAG Architecture")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.markdown(
        """
        <section class="devtrace-hero">
            <div class="devtrace-kicker">AI-powered developer productivity</div>
            <h1 class="devtrace-title">DevTrace AI</h1>
            <div class="devtrace-subtitle">
                Understand any codebase faster. Explore project structure,
                trace dependencies, inspect code quality, and ask grounded
                questions about your code using Retrieval-Augmented Generation.
            </div>
            <div style="margin-top:1rem">
                <span class="devtrace-pill">Multi-language analysis</span>
                <span class="devtrace-pill">RAG-powered assistant</span>
                <span class="devtrace-pill">Semantic code search</span>
                <span class="devtrace-pill">Dependency intelligence</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### What is DevTrace AI?")
    st.markdown(
        """
        DevTrace AI is an **Intelligent Multi-Language Codebase Understanding
        Platform**. It ingests source files and project documentation, organizes
        code into searchable chunks, creates semantic embeddings, and retrieves
        relevant project context to support code exploration and question
        answering. It is designed to help developers understand unfamiliar or
        complex repositories without manually searching every file.
        """
    )

    st.markdown("### Explore the platform")
    feature_cols = st.columns(3)
    feature_cards = [
        ("01 · Project intelligence", "Upload individual files, multiple files, folders, or ZIP projects. Browse file categories, languages, and source content."),
        ("02 · Code understanding", "Inspect functions, classes, imports, code metrics, and code-quality signals for supported source files."),
        ("03 · Dependency insights", "Visualize internal file relationships and review direct dependencies, dependents, and potential change impact."),
        ("04 · AI code assistant", "Ask questions about the indexed project. Answers use retrieved project context through the RAG pipeline."),
        ("05 · Semantic retrieval", "Find conceptually relevant code chunks instead of relying only on exact keyword matches."),
        ("06 · Developer workflow", "Use a single workspace to explore project structure, investigate code, and understand relationships.")
    ]
    for idx, (title, description) in enumerate(feature_cards):
        with feature_cols[idx % 3]:
            st.markdown(
                f'<div class="devtrace-card"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True
            )

    st.markdown("")
    st.markdown("### How it works")
    flow_cols = st.columns(4)
    flow = [
        ("1. Ingest", "Load source code and project files."),
        ("2. Process", "Classify, parse, and chunk content."),
        ("3. Index", "Generate embeddings and store vectors."),
        ("4. Explore", "Retrieve context, analyze, and ask questions.")
    ]
    for col, (title, description) in zip(flow_cols, flow):
        with col:
            st.markdown(
                f'<div class="devtrace-card" style="min-height:125px"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True
            )

    st.divider()
    st.markdown("### Your workspace")
    if not st.session_state.project_files:
        st.info("Your workspace is ready. Open **Upload Project** in the sidebar to add a codebase and begin exploring.")
    else:
        display_project_summary()

    st.markdown(
        '<div class="devtrace-footer">DevTrace AI · Intelligent Multi-Language Codebase Understanding · Generative AI / RAG</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# UPLOAD PROJECT
# --------------------------------------------------

elif page == "Upload Project":

    st.title("📂 Upload Your Project")

    st.write(
        "Choose how you want to upload your project files."
    )

    upload_option = st.radio(
        "Upload Method",
        [
            "Individual File",
            "Multiple Files",
            "Folder Upload",
            "ZIP Project"
        ],
        horizontal=True
    )

    # INDIVIDUAL FILE

    if upload_option == "Individual File":

        uploaded_file = st.file_uploader(
            "Choose a file",
            accept_multiple_files=False
        )

        if uploaded_file is not None:

            if st.button("Process File"):

                try:

                    from ingestion.file_loader import load_file

                    result = load_file(uploaded_file)

                    if add_files([result]):

                        st.success(
                            "File processed and added to the project!"
                        )

                    st.json({
                        "File Name": result.get("file_name"),
                        "Category": result.get("category"),
                        "Language": result.get("language")
                    })

                except Exception as error:

                    st.error(
                        f"File processing failed: {error}"
                    )

    # MULTIPLE FILES

    elif upload_option == "Multiple Files":

        uploaded_files = st.file_uploader(
            "Choose multiple files",
            accept_multiple_files=True
        )

        if uploaded_files:

            if st.button("Process Files"):

                try:

                    from ingestion.file_loader import load_multiple_files

                    results = load_multiple_files(uploaded_files)

                    if add_files(results):

                        st.success(
                            f"{len(results)} files uploaded successfully."
                        )

                except Exception as error:

                    st.error(
                        f"File processing failed: {error}"
                    )

    # FOLDER UPLOAD

    elif upload_option == "Folder Upload":

        st.info(
            "Select a project folder using directory upload. "
            "If directory selection is unavailable, "
            "upload the folder as a ZIP file instead."
        )

        try:

            uploaded_files = st.file_uploader(
                "Choose a project folder",
                accept_multiple_files="directory"
            )

            if uploaded_files:

                if st.button("Process Folder"):

                    try:

                        from ingestion.file_loader import load_multiple_files

                        results = load_multiple_files(uploaded_files)

                        if add_files(results, replace=True):

                            st.success(
                                f"Project folder loaded with "
                                f"{len(results)} files."
                            )

                    except Exception as error:

                        st.error(
                            f"Folder processing failed: {error}"
                        )

        except Exception:

            st.warning(
                "Directory upload is not supported here. "
                "Please use ZIP Project upload."
            )

    # ZIP PROJECT

    elif upload_option == "ZIP Project":

        uploaded_zip = st.file_uploader(
            "Upload ZIP project",
            type=["zip"]
        )

        if uploaded_zip is not None:

            if st.button("Extract and Process ZIP"):

                try:

                    from ingestion.zip_loader import load_zip_file

                    result = load_zip_file(uploaded_zip)

                    zip_files = result.get("files", [])

                    if add_files(zip_files, replace=True):

                        st.success(
                            f"Successfully loaded the ZIP project "
                            f"with {len(zip_files)} files."
                        )

                except Exception as error:

                    st.error(
                        f"ZIP processing failed: {error}"
                    )


# --------------------------------------------------
# PROJECT EXPLORER
# --------------------------------------------------

elif page == "Project Explorer":

    st.title("🗂️ Project Explorer")

    if not st.session_state.project_files:

        st.info(
            "No project files loaded. "
            "Go to Upload Project to add files."
        )

    else:

        display_project_summary()

        st.divider()

        st.subheader("View File Content")

        file_names = [
            item.get("file_name", "Unknown")
            for item in st.session_state.project_files
        ]

        selected_file = st.selectbox(
            "Select a file",
            file_names
        )

        selected_data = next(
            (
                item for item in st.session_state.project_files
                if item.get("file_name") == selected_file
            ),
            None
        )

        if st.button("🗑️ Delete Selected File"):

            st.session_state.project_files = [
                item for item in st.session_state.project_files
                if item.get("file_name") != selected_file
            ]

            st.session_state.analysis_results.pop(
                selected_file,
                None
            )

            st.success(
                f"{selected_file} deleted successfully!"
            )

            st.rerun()

        if selected_data:

            st.divider()

            st.subheader("File Information")

            st.write(
                f"**Category:** "
                f"{selected_data.get('category', 'Unknown')}"
            )

            st.write(
                f"**Language:** "
                f"{selected_data.get('language') or 'N/A'}"
            )

            content = selected_data.get("content", "")

            st.subheader("File Content")

            if content:

                st.code(
                    content,
                    language=selected_data.get("language", None)
                )

            else:

                st.info("No readable text content available.")

            # CODE ANALYSIS

            if (
                selected_data.get("category") == "Source Code"
                and content
            ):

                st.divider()

                st.subheader("🔍 Code Structural Analysis")

                if st.button(
                    "Analyze Code",
                    key=f"analyze_{selected_file}"
                ):

                    try:

                        from processing.code_parser import parse_code
                        from processing.code_metrics import analyze_code_metrics
                        from processing.code_quality import analyze_code_quality

                        analysis = parse_code(
                            selected_file,
                            content
                        )

                        if analysis.get("success"):

                            metrics = analyze_code_metrics(content)

                            quality = analyze_code_quality(content)

                            st.session_state.analysis_results[
                                selected_file
                            ] = {
                                "structural": analysis,
                                "metrics": metrics,
                                "quality": quality
                            }

                            st.success(
                                "Code analysis completed successfully!"
                            )

                        else:

                            st.error(
                                analysis.get(
                                    "error",
                                    "Code analysis failed."
                                )
                            )

                    except Exception as error:

                        st.error(
                            f"Code analysis failed: {error}"
                        )

                # DISPLAY SAVED RESULTS

                results = st.session_state.analysis_results.get(
                    selected_file
                )

                if results:

                    analysis = results["structural"]
                    metrics = results["metrics"]
                    quality = results["quality"]

                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric(
                        "Functions",
                        len(analysis.get("functions", []))
                    )

                    col2.metric(
                        "Methods",
                        len(analysis.get("methods", []))
                    )

                    col3.metric(
                        "Classes",
                        len(analysis.get("classes", []))
                    )

                    col4.metric(
                        "Imports",
                        len(analysis.get("imports", []))
                    )

                    st.subheader("Functions")
                    st.json(analysis.get("functions", []))

                    st.subheader("Methods")
                    st.json(analysis.get("methods", []))

                    st.subheader("Classes")
                    st.json(analysis.get("classes", []))

                    st.subheader("Imports")
                    st.json(analysis.get("imports", []))

                    if analysis.get("structs"):

                        st.subheader("Structures")
                        st.json(analysis["structs"])

                    if analysis.get("interfaces"):

                        st.subheader("Interfaces")
                        st.json(analysis["interfaces"])

                    if analysis.get("enums"):

                        st.subheader("Enums")
                        st.json(analysis["enums"])

                    st.divider()

                    st.subheader("📊 Code Metrics Analysis")

                    col1, col2, col3, col4, col5 = st.columns(5)

                    col1.metric(
                        "Total Lines",
                        metrics["total_lines"]
                    )

                    col2.metric(
                        "Code Lines",
                        metrics["code_lines"]
                    )

                    col3.metric(
                        "Blank Lines",
                        metrics["blank_lines"]
                    )

                    col4.metric(
                        "Comment Lines",
                        metrics["comment_lines"]
                    )

                    col5.metric(
                        "Cyclomatic Complexity",
                        metrics["cyclomatic_complexity"]
                        if metrics["cyclomatic_complexity"] is not None
                        else "N/A"
                    )

                    st.divider()

                    st.subheader("🛡️ Code Quality Analysis")

                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric(
                        "Unused Imports",
                        len(quality["unused_imports"])
                    )

                    col2.metric(
                        "Duplicate Functions",
                        len(quality["duplicate_functions"])
                    )

                    col3.metric(
                        "Long Functions",
                        len(quality["long_functions"])
                    )

                    col4.metric(
                        "Missing Docstrings",
                        len(quality["missing_docstrings"])
                    )

                    if quality["unused_imports"]:

                        st.warning("Unused Imports")
                        st.write(quality["unused_imports"])

                    if quality["duplicate_functions"]:

                        st.warning("Duplicate Functions")
                        st.write(quality["duplicate_functions"])

                    if quality["long_functions"]:

                        st.warning("Long Functions")
                        st.json(quality["long_functions"])

                    if quality["missing_docstrings"]:

                        st.warning("Missing Docstrings")
                        st.json(quality["missing_docstrings"])

                    if quality["errors"]:

                        st.error("Code Quality Analysis Errors")
                        st.write(quality["errors"])

                    else:

                        st.success(
                            "Code Quality Analysis completed!"
                        )

                    with st.expander("View Analysis Details"):

                        st.write("Actual code content:")
                        st.code(content)

                        st.write("Metrics JSON:")
                        st.json(metrics)


# --------------------------------------------------
# DEPENDENCY ANALYSIS
# --------------------------------------------------

elif page == "Dependency Analysis":

    from graph.dependency_analyzer import (
        build_dependency_graph,
        get_dependency_summary
    )

    from graph.graph_visualizer import (
        create_dependency_visualization
    )

    from graph.change_impact_analyzer import (
        analyze_change_impact
    )

    import streamlit.components.v1 as components

    st.title("Dependency Analysis")

    st.markdown(
        "Explore file dependencies and understand the impact "
        "of changing individual project files."
    )

    project_files = st.session_state.project_files

    if not project_files:

        st.warning(
            "Please upload a project before analyzing dependencies."
        )

    else:

        with st.spinner("Analyzing project dependencies..."):

            dependency_graph = build_dependency_graph(project_files)

            dependency_summary = get_dependency_summary(
                dependency_graph
            )

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Files",
            dependency_summary["total_files"]
        )

        col2.metric(
            "Dependencies",
            dependency_summary["total_dependencies"]
        )

        st.divider()

        st.subheader("Project Dependency Graph")

        if dependency_graph.number_of_nodes() > 0:

            html_file = create_dependency_visualization(
                dependency_graph
            )

            if html_file:

                with open(
                    html_file,
                    "r",
                    encoding="utf-8"
                ) as file:

                    graph_html = file.read()

                components.html(
                    graph_html,
                    height=620,
                    scrolling=True
                )

        else:

            st.info(
                "No project files available for dependency analysis."
            )

        st.divider()

        st.subheader("File Dependency Details")

        for file_name, details in dependency_summary["files"].items():

            with st.expander(file_name):

                st.write("Dependencies:")

                if details["dependencies"]:

                    for dependency in details["dependencies"]:
                        st.write("- ", dependency)

                else:

                    st.write("No internal dependencies.")

                st.write("Dependents:")

                if details["dependents"]:

                    for dependent in details["dependents"]:
                        st.write("- ", dependent)

                else:

                    st.write("No dependent files.")

        st.divider()

        st.subheader("Change Impact Analyzer")

        file_names = list(dependency_graph.nodes)

        if file_names:

            selected_file = st.selectbox(
                "Select a file to analyze",
                file_names
            )

            if st.button("Analyze Change Impact"):

                impact = analyze_change_impact(
                    dependency_graph,
                    selected_file
                )

                st.success("Impact analysis completed!")

                st.write("### Direct Dependencies")

                if impact["direct_dependencies"]:

                    for item in impact["direct_dependencies"]:
                        st.write("- ", item)

                else:

                    st.write("No direct dependencies.")

                st.write("### Direct Dependents")

                if impact["direct_dependents"]:

                    for item in impact["direct_dependents"]:
                        st.write("- ", item)

                else:

                    st.write("No direct dependents.")

                st.write("### Potentially Affected Files")

                if impact["affected_files"]:

                    for item in impact["affected_files"]:
                        st.write("- ", item)

                else:

                    st.write(
                        "No other affected files identified."
                    )

                st.write("### Testing Suggestions")

                for suggestion in impact["testing_suggestions"]:
                    st.write("- ", suggestion)


# --------------------------------------------------
# AI CODE ASSISTANT
# --------------------------------------------------

elif page == "AI Code Assistant":

    st.title("🤖 AI Code Assistant")

    st.markdown(
        """
        Ask questions about your uploaded project.
        DevTrace AI retrieves relevant code and generates
        answers using Retrieval-Augmented Generation.
        """
    )

    st.divider()

    if not st.session_state.project_files:

        st.warning(
            "Please upload a project before using AI Code Assistant."
        )

    else:

        col1, col2 = st.columns([5, 1])

        with col1:

            st.caption(
                f"Project: {st.session_state.project_name}"
            )

        with col2:

            if st.button("Clear Chat"):

                st.session_state.chat_history = []

                st.rerun()

        # DISPLAY CHAT HISTORY

        for chat in st.session_state.chat_history:

            with st.chat_message("user"):
                st.write(chat["question"])

            with st.chat_message("assistant"):

                st.markdown(chat["answer"])

                with st.expander("View Retrieved Sources"):

                    for chunk in chat["retrieved_chunks"]:

                        metadata = chunk.get("metadata", {})

                        file_name = metadata.get(
                            "file_name",
                            "Unknown"
                        )

                        st.markdown(
                            f"**Source File:** `{file_name}`"
                        )

                        st.code(
                            chunk.get("content", ""),
                            language="python"
                        )

                        st.divider()

        # USER QUESTION

        question = st.chat_input(
            "Ask anything about your codebase..."
        )

        if question:

            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):

                with st.spinner(
                    "Analyzing your codebase..."
                ):

                    try:

                        # RAG loads only when a question is submitted.

                        from intelligence.rag_pipeline import run_rag_pipeline

                        result = run_rag_pipeline(
                            question,
                            top_k=5
                        )

                        answer = result["answer"]

                        retrieved_chunks = result[
                            "retrieved_chunks"
                        ]

                        st.markdown(answer)

                        with st.expander(
                            "View Retrieved Sources"
                        ):

                            if retrieved_chunks:

                                for chunk in retrieved_chunks:

                                    metadata = chunk.get(
                                        "metadata",
                                        {}
                                    )

                                    file_name = metadata.get(
                                        "file_name",
                                        "Unknown"
                                    )

                                    st.markdown(
                                        f"**Source File:** `{file_name}`"
                                    )

                                    st.code(
                                        chunk.get("content", ""),
                                        language="python"
                                    )

                                    st.divider()

                            else:

                                st.info(
                                    "No relevant source files retrieved."
                                )

                        st.session_state.chat_history.append(
                            {
                                "question": question,
                                "answer": answer,
                                "retrieved_chunks": retrieved_chunks
                            }
                        )

                    except Exception as error:

                        st.error(
                            f"Unable to generate answer: {error}"
                        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "DevTrace AI | Multi-Language Codebase Understanding Platform"
)