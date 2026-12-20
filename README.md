# 🔍 DevTrace AI
### Intelligent Multi-Language Codebase Understanding

**DevTrace AI** is a Generative AI-powered codebase understanding application designed to help developers explore, analyze, and understand software projects using Retrieval-Augmented Generation (RAG).

It combines code ingestion, semantic search, vector embeddings, dependency analysis, and a locally running Large Language Model to provide context-aware assistance for uploaded codebases.

---

## 🚀 Features

### 📊 Dashboard
- View project information and analysis summaries.
- Explore indexed project statistics.
- Get an overview of uploaded codebase content.

### 📁 Project Upload
- Upload individual files.
- Upload multiple files.
- Upload complete project folders.
- Upload ZIP archives.

### 🔎 Project Explorer
- Explore uploaded project files.
- Identify file types and programming languages.
- View code metrics and quality information.

### 🕸️ Dependency Analysis
- Analyze relationships between project files.
- Visualize dependencies.
- Explore potential change impacts.

### 🤖 AI Code Assistant
- Ask natural-language questions about uploaded code.
- Retrieve relevant code context through semantic search.
- Generate context-aware responses using RAG.
- Use a locally hosted LLM through Ollama.

---

## 🏗️ System Architecture

DevTrace AI follows a Retrieval-Augmented Generation architecture.

1. **Project Ingestion:** Accepts source files, folders, and ZIP archives.
2. **File Classification:** Identifies supported file types and programming languages.
3. **Code Processing:** Parses files, extracts information, and creates meaningful chunks.
4. **Embedding Generation:** Converts code chunks into numerical vector representations.
5. **Vector Storage:** Stores embeddings in ChromaDB.
6. **Semantic Retrieval:** Retrieves relevant code chunks based on user queries.
7. **LLM Generation:** Uses Ollama to generate responses grounded in retrieved project context.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Code Intelligence | Python AST, Code Parsing |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Generative AI | Ollama |
| Local LLM | Qwen 2.5:3B |
| Dependency Visualization | Graph Analysis |
| Testing | Pytest |

---

## 📂 Project Structure

```text
DevTrace-AI/
│
├── app.py
│
├── graph/
│   ├── change_impact_analyzer.py
│   ├── dependency_analyzer.py
│   └── graph_visualizer.py
│
├── ingestion/
│   ├── file_classifier.py
│   ├── file_loader.py
│   ├── folder_loader.py
│   └── zip_loader.py
│
├── intelligence/
│   ├── code_assistant.py
│   ├── impact_analyzer.py
│   ├── llm_generator.py
│   ├── rag_engine.py
│   └── rag_pipeline.py
│
├── processing/
│   ├── code_chunker.py
│   ├── code_metrics.py
│   ├── code_parser.py
│   ├── code_quality.py
│   ├── document_chunker.py
│   ├── document_parser.py
│   ├── embedding_generator.py
│   ├── language_detector.py
│   └── project_indexer.py
│
├── retrieval/
│   ├── retrieval.py
│   ├── retriever.py
│   ├── semantic_search.py
│   └── vector_store.py
│
├── tests/
│
├── requirements.txt
├── PROJECT_OVERVIEW.md
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/lakshmilikhithaMaridi/DevTrace-AI.git
```

```bash
cd DevTrace-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### 4. Set Up Ollama

Install Ollama and download the required model:

```bash
ollama pull qwen2.5:3b
```

Make sure the Ollama service is running before using the AI Code Assistant.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal to access DevTrace AI.

---

## 🧪 Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The project has successfully passed **73 automated tests** during development.

---

## 🎯 Project Objectives

- Simplify understanding of complex software codebases.
- Enable semantic exploration of source code.
- Provide AI-powered code assistance.
- Identify dependencies between project files.
- Support change impact analysis.
- Demonstrate the practical application of RAG and Generative AI.

---

## 🔮 Future Enhancements

- Advanced code relationship analysis.
- More comprehensive programming language support.
- Improved code summarization.
- Enhanced retrieval accuracy.
- Additional software quality analysis capabilities.

---

## 👩‍💻 Author

**Lakshmi Likhitha Maridi**

B.Tech – Computer Science and Engineering (Artificial Intelligence & Machine Learning)

GitHub: [lakshmilikhithaMaridi](https://github.com/lakshmilikhithaMaridi)

---

## ⭐ Support

If you find this project interesting, consider giving the repository a star!

**DevTrace AI – Making Codebases Easier to Understand with Generative AI.**