# DevTrace AI
### Intelligent Multi-Language Codebase Understanding

**DevTrace AI** is a Generative AI-powered application that helps developers understand, explore, and analyze software projects using Retrieval-Augmented Generation (RAG).

It combines semantic code retrieval, vector embeddings, code analysis, dependency detection, and a locally hosted Large Language Model to provide context-aware assistance.

## Key Features

### 1. Project Upload
- Individual file upload
- Multiple file upload
- Folder upload
- ZIP project upload

### 2. Project Explorer
- Browse uploaded project files.
- Identify file types and programming languages.
- View code structure and file contents.

### 3. Code Analysis
- Function, class, method, and import extraction.
- Code metrics analysis.
- Code quality analysis.

### 4. Dependency Analysis
- Identify relationships between project files.
- Explore dependencies and dependents.
- Visualize project relationships.

### 5. Change Impact Analysis
- Identify files potentially affected by code modifications.
- Display direct dependencies and dependents.
- Generate testing suggestions.

### 6. AI Code Assistant
- Ask natural-language questions about uploaded projects.
- Retrieve relevant code using semantic search.
- Generate context-aware answers using RAG.
- Run the language model locally through Ollama.

## System Architecture

DevTrace AI follows a Retrieval-Augmented Generation workflow:

1. **Project Ingestion:** Accepts uploaded files, folders, and ZIP archives.
2. **File Classification:** Identifies file types and programming languages.
3. **Code Processing:** Parses project files and generates meaningful chunks.
4. **Embedding Generation:** Converts chunks into vector representations.
5. **Vector Storage:** Stores embeddings in ChromaDB.
6. **Semantic Retrieval:** Retrieves relevant project content for user queries.
7. **Response Generation:** Uses Ollama and Qwen 2.5:3B to generate context-aware responses using retrieved information.

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Code Analysis | Python AST, Tree-sitter |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Framework | Sentence Transformers |
| Vector Database | ChromaDB |
| Generative AI Runtime | Ollama |
| Language Model | Qwen 2.5:3B |
| Dependency Analysis | NetworkX |
| Visualization | PyVis |
| Testing | Pytest |

## Project Structure

```text
DevTrace-AI/
├── app.py
├── graph/
├── ingestion/
├── intelligence/
├── processing/
├── retrieval/
├── tests/
├── workspace/
├── requirements.txt
├── PROJECT_OVERVIEW.md
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/lakshmilikhithaMaridi/DevTrace-AI.git
cd DevTrace-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull qwen2.5:3b
```

Ensure the Ollama service is running.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local address displayed in the terminal.

## Testing

DevTrace AI uses Pytest for automated testing.

Run:

```bash
python -m pytest -v
```

**Latest verified result: 192 tests passed.**

## Project Objectives

- Simplify software codebase understanding.
- Enable semantic exploration of source code.
- Provide AI-powered code assistance.
- Identify relationships between project files.
- Analyze potential impacts of code modifications.
- Demonstrate practical applications of RAG and Generative AI.

## Future Enhancements

- Expanded programming language support.
- Advanced cross-language dependency analysis.
- Improved code summarization.
- Further retrieval accuracy and performance improvements.

## Author

**Lakshmi Likhitha Maridi**

B.Tech – Computer Science and Engineering
Artificial Intelligence and Machine Learning

GitHub: lakshmilikhithaMaridi
