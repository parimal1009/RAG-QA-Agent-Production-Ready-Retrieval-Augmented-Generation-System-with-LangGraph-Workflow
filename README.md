# RAG Q&A Agent

A production-ready Retrieval-Augmented Generation (RAG) based Q&A system built with LangGraph, featuring a four-node workflow architecture for intelligent question answering.

## 🌟 Features

- **LangGraph Workflow**: Four-node architecture (Plan → Retrieve → Answer → Reflect)
- **Vector Search**: FAISS-based similarity search with HuggingFace embeddings
- **LLM Integration**: Groq API with Llama 3.3 70B
- **Interactive UI**: Streamlit-based web interface
- **Comprehensive Evaluation**: RAGAs metrics, BLEU, ROUGE, BERTScore
- **Production-Ready**: Type hints, error handling, logging, and testing

## 📋 Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Configuration](#configuration)
- [Evaluation](#evaluation)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

## 🏗️ Architecture

### Four-Node LangGraph Workflow

```
┌─────────┐     ┌──────────┐     ┌────────┐     ┌─────────┐
│  Plan   │────▶│ Retrieve │────▶│ Answer │────▶│ Reflect │
└─────────┘     └──────────┘     └────────┘     └─────────┘
     │                                                 │
     │                                                 │
     └─────────────────────────────────────────────────┘
                    (Retry if needed)
```

1. **Plan Node**: Analyzes the query and determines if retrieval is needed
2. **Retrieve Node**: Fetches relevant documents using FAISS vector search
3. **Answer Node**: Generates answer using Groq LLM with retrieved context
4. **Reflect Node**: Evaluates answer quality and decides if retry is needed

### Technology Stack

- **LangGraph**: Workflow orchestration
- **FAISS**: Vector database for similarity search
- **HuggingFace**: Embeddings (BAAI/bge-small-en-v1.5)
- **Groq**: LLM API (Llama 3.3 70B)
- **Streamlit**: Web UI
- **RAGAs**: RAG evaluation metrics

## 🚀 Installation

### Prerequisites

- Python 3.9+
- Groq API key ([Get one here](https://console.groq.com))

### Setup

1. **Clone the repository**:
```bash
cd rag-qa-agent
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=your_api_key_here
```

## ⚡ Quick Start

### 1. Load Documents

First, load your documents into the vector store:

```bash
python main.py --mode load --data-dir ./data/raw
```

This will:
- Process all `.txt` files in the data directory
- Generate embeddings
- Create and save the FAISS index

### 2. Run Interactive Mode

```bash
python main.py --mode interactive
```

Ask questions and get answers in the terminal.

### 3. Launch Web UI

```bash
python main.py --mode ui
```

Or directly:
```bash
streamlit run src/ui/streamlit_app.py
```

Access the UI at `http://localhost:8501`

## 📖 Usage

### Interactive Mode

```bash
python main.py --mode interactive
```

Example session:
```
🤔 Your question: What is renewable energy?

⚙️  Processing...

🤖 Answer:
Renewable energy is energy derived from natural sources that are 
replenished at a higher rate than they are consumed...

📊 Quality Score: 8.5/10
✓ Relevant: True

📚 Retrieved 5 documents
  1. renewable_energy_overview.txt (score: 0.892)
  2. solar_power_technology.txt (score: 0.756)
  3. wind_energy_systems.txt (score: 0.723)
```

### Streamlit UI

The web interface provides:
- Text input for questions
- Real-time answer generation
- Retrieved documents with relevance scores
- Reflection metrics
- Conversation history
- Adjustable settings (top-k, temperature, reflection)

### Programmatic Usage

```python
from src.utils.config import Config
from src.llm.groq_client import GroqClient
from src.retrieval.retriever import RAGRetriever
from src.agent.graph import create_agent_graph

# Initialize components
config = Config()
llm_client = GroqClient(config)
retriever = RAGRetriever(config)

# Load index
retriever.load_index()

# Create agent
agent_graph = create_agent_graph(config, llm_client, retriever)

# Run query
initial_state = {
    'query': 'What is solar power?',
    'plan': None,
    'needs_retrieval': True,
    'retrieved_docs': [],
    'context': None,
    'answer': None,
    'reflection_score': None,
    'is_relevant': True,
    'should_retry': False,
    'iteration': 0,
    'messages': [],
    'metadata': {}
}

result = agent_graph.invoke(initial_state)
print(result['answer'])
```

## ⚙️ Configuration

### config.yaml

Main configuration file at `config/config.yaml`:

```yaml
llm:
  provider: groq
  model: llama-3.3-70b-versatile
  temperature: 0.1
  max_tokens: 1024

embeddings:
  model: BAAI/bge-small-en-v1.5
  device: cpu
  normalize: true

retrieval:
  top_k: 5
  chunk_size: 500
  chunk_overlap: 50

agent:
  max_iterations: 3
  reflection_threshold: 7.0
  enable_reflection: true
```

### Environment Variables

Set in `.env` file:

- `GROQ_API_KEY`: Your Groq API key (required)
- `LANGCHAIN_TRACING_V2`: Enable LangSmith tracing (optional)
- `LANGCHAIN_API_KEY`: LangSmith API key (optional)
- `LANGCHAIN_PROJECT`: LangSmith project name (optional)

## 📊 Evaluation

### RAGAs Metrics

Evaluate RAG performance:

```python
from src.evaluation.ragas_eval import RAGASEvaluator

evaluator = RAGASEvaluator()

scores = evaluator.evaluate_single(
    question="What is renewable energy?",
    answer="Renewable energy is...",
    contexts=["Context 1", "Context 2"],
    ground_truth="Reference answer"
)

print(scores)
# {'context_precision': 0.85, 'context_recall': 0.90, 
#  'faithfulness': 0.88, 'answer_relevancy': 0.92}
```

### Traditional Metrics

```python
from src.evaluation.metrics import TraditionalMetrics

metrics = TraditionalMetrics()

scores = metrics.evaluate_single(
    reference="Reference answer",
    candidate="Generated answer"
)

print(scores)
# {'bleu': 0.45, 'rouge1': 0.67, 'rouge2': 0.52, 
#  'rougeL': 0.61, 'bertscore_f1': 0.89}
```

## 📁 Project Structure

```
rag-qa-agent/
├── src/
│   ├── agent/              # LangGraph workflow
│   │   ├── graph.py        # Workflow definition
│   │   ├── nodes.py        # Node implementations
│   │   └── state.py        # State management
│   ├── retrieval/          # RAG components
│   │   ├── embeddings.py   # HuggingFace embeddings
│   │   ├── vector_store.py # FAISS vector database
│   │   └── retriever.py    # RAG retrieval logic
│   ├── llm/                # LLM integration
│   │   └── groq_client.py  # Groq API client
│   ├── evaluation/         # Evaluation metrics
│   │   ├── ragas_eval.py   # RAGAs evaluation
│   │   └── metrics.py      # Traditional metrics
│   ├── utils/              # Utilities
│   │   ├── config.py       # Configuration
│   │   └── logger.py       # Logging
│   └── ui/                 # User interface
│       └── streamlit_app.py
├── data/
│   ├── raw/                # Original documents
│   └── processed/          # Processed data & index
├── tests/                  # Test suite
├── config/                 # Configuration files
├── main.py                 # Entry point
└── requirements.txt
```

## 🔧 Troubleshooting

### Common Issues

**1. "GROQ_API_KEY not found"**
- Ensure `.env` file exists with valid API key
- Check that python-dotenv is installed

**2. "No vector store found"**
- Run `python main.py --mode load` to create index
- Check that documents exist in `data/raw/`

**3. "Module not found" errors**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Activate virtual environment

**4. FAISS installation issues on Windows**
- Use `faiss-cpu` instead of `faiss-gpu`
- Install via: `pip install faiss-cpu`

**5. Out of memory errors**
- Reduce `chunk_size` in config
- Reduce `top_k` retrieval parameter
- Use smaller embedding model

### Performance Optimization

- **Faster embeddings**: Use GPU if available (change `device: cuda` in config)
- **Reduce latency**: Lower `top_k` value
- **Better accuracy**: Increase `chunk_overlap` and `top_k`

## 🧪 Testing

Run tests:

```bash
pytest tests/ -v
```

Run specific test file:

```bash
pytest tests/test_retrieval.py -v
```

## 📝 Example Queries

Try these questions with the included sample documents:

- "What is renewable energy?"
- "How do solar panels work?"
- "What are the benefits of wind energy?"
- "How does energy storage help with renewables?"
- "What is the role of renewable energy in climate change mitigation?"

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- LangChain and LangGraph teams
- Groq for LLM API access
- HuggingFace for embeddings
- FAISS team at Meta AI

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**Built with ❤️ using LangGraph, FAISS, and Groq**
