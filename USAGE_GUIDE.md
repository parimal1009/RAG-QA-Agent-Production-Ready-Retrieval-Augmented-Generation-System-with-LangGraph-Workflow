# Usage Guide

Complete guide for using the RAG Q&A Agent in various scenarios.

## Table of Contents

1. [Installation](#installation)
2. [Basic Usage](#basic-usage)
3. [Advanced Usage](#advanced-usage)
4. [Configuration](#configuration)
5. [Evaluation](#evaluation)
6. [Troubleshooting](#troubleshooting)
7. [Best Practices](#best-practices)

## Installation

### Quick Install (Windows)

```bash
quickstart.bat
```

### Quick Install (Linux/Mac)

```bash
chmod +x quickstart.sh
./quickstart.sh
```

### Manual Install

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Load documents
python main.py --mode load
```

## Basic Usage

### 1. Interactive Mode

Best for: Quick questions, testing, exploration

```bash
python main.py --mode interactive
```

Example session:
```
🤔 Your question: What is renewable energy?

⚙️  Processing...

🤖 Answer:
Renewable energy is energy derived from natural sources that are 
replenished at a higher rate than they are consumed. These sources 
include sunlight, wind, water, and geothermal heat...

📊 Quality Score: 8.5/10
✓ Relevant: True

📚 Retrieved 5 documents
  1. renewable_energy_overview.txt (score: 0.892)
  2. solar_power_technology.txt (score: 0.756)
```

### 2. Web UI Mode

Best for: Interactive exploration, demonstrations, non-technical users

```bash
python main.py --mode ui
```

Or directly:
```bash
streamlit run src/ui/streamlit_app.py
```

Access at: http://localhost:8501

Features:
- Text input for questions
- Real-time answers
- Document viewer
- Settings panel
- Conversation history

### 3. Programmatic Usage

Best for: Integration, automation, custom applications

```python
from src.utils.config import Config
from src.llm.groq_client import GroqClient
from src.retrieval.retriever import RAGRetriever
from src.agent.graph import create_agent_graph

# Initialize
config = Config()
llm_client = GroqClient(config)
retriever = RAGRetriever(config)
retriever.load_index()

# Create agent
agent = create_agent_graph(config, llm_client, retriever)

# Query
state = {
    'query': 'How do solar panels work?',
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

result = agent.invoke(state)
print(result['answer'])
```

## Advanced Usage

### Custom Document Loading

```python
from src.retrieval.retriever import RAGRetriever
from src.utils.config import Config

config = Config()
retriever = RAGRetriever(config)

# Load specific documents
doc_paths = [
    'path/to/doc1.txt',
    'path/to/doc2.txt'
]
retriever.load_documents(doc_paths)

# Save index
retriever.save_index()
```

### Custom Chunking Strategy

```python
# Modify config
config.retrieval.chunk_size = 1000
config.retrieval.chunk_overlap = 100

# Or in code
retriever = RAGRetriever(config)
chunks = retriever.chunk_text(
    text="Your long document text...",
    source="custom_doc.txt"
)
```

### Batch Processing

```python
questions = [
    "What is solar power?",
    "How does wind energy work?",
    "What is energy storage?"
]

results = []
for question in questions:
    state = create_initial_state(question)
    result = agent.invoke(state)
    results.append({
        'question': question,
        'answer': result['answer'],
        'score': result.get('reflection_score')
    })
```

### Custom LLM Parameters

```python
# Adjust temperature for creativity
config.llm.temperature = 0.7  # More creative
config.llm.temperature = 0.1  # More focused

# Adjust max tokens
config.llm.max_tokens = 2048  # Longer answers

# Create new client with custom settings
llm_client = GroqClient(config)
```

### Custom Retrieval Parameters

```python
# Retrieve more documents
results = retriever.retrieve(query, top_k=10)

# Retrieve fewer for faster processing
results = retriever.retrieve(query, top_k=3)
```

## Configuration

### Environment Variables

Create `.env` file:

```bash
# Required
GROQ_API_KEY=your_api_key_here

# Optional - LangSmith Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=rag-qa-agent

# Optional - Model Settings
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
LLM_MODEL=llama-3.3-70b-versatile
LLM_TEMPERATURE=0.1
```

### YAML Configuration

Edit `config/config.yaml`:

```yaml
llm:
  provider: groq
  model: llama-3.3-70b-versatile
  temperature: 0.1
  max_tokens: 1024
  top_p: 0.9

embeddings:
  model: BAAI/bge-small-en-v1.5
  device: cpu  # or 'cuda' for GPU
  normalize: true

retrieval:
  top_k: 5
  chunk_size: 500
  chunk_overlap: 50
  search_type: similarity

agent:
  max_iterations: 3
  reflection_threshold: 7.0
  enable_reflection: true
```

### Runtime Configuration

```python
# Load config
config = Config()

# Modify settings
config.llm.temperature = 0.5
config.retrieval.top_k = 10
config.agent.enable_reflection = False

# Use modified config
llm_client = GroqClient(config)
```

## Evaluation

### Quick Evaluation

```bash
python evaluate.py
```

Output:
```
================================
EVALUATION SUMMARY
================================

Total examples: 5
Successful: 5
Failed: 0

--------------------------------
AVERAGE METRICS
--------------------------------
reflection_score    : 8.200
bleu                : 0.456
rouge1              : 0.678
rouge2              : 0.523
rougeL              : 0.612
bertscore_f1        : 0.891
```

### Custom Evaluation Dataset

Create `my_eval.json`:

```json
[
  {
    "question": "What is renewable energy?",
    "ground_truth": "Renewable energy is..."
  },
  {
    "question": "How do solar panels work?",
    "ground_truth": "Solar panels work by..."
  }
]
```

Run evaluation:

```bash
python evaluate.py --dataset my_eval.json --output my_results.json
```

### Programmatic Evaluation

```python
from src.evaluation.ragas_eval import RAGASEvaluator
from src.evaluation.metrics import TraditionalMetrics

# RAGAs evaluation
ragas = RAGASEvaluator()
scores = ragas.evaluate_single(
    question="What is solar power?",
    answer="Solar power is...",
    contexts=["Context 1", "Context 2"],
    ground_truth="Reference answer"
)

# Traditional metrics
metrics = TraditionalMetrics()
scores = metrics.evaluate_single(
    reference="Reference answer",
    candidate="Generated answer"
)
```

## Troubleshooting

### Issue: "GROQ_API_KEY not found"

**Solution**:
```bash
# Check .env file exists
ls .env

# Verify key is set
cat .env | grep GROQ_API_KEY

# If missing, add it
echo "GROQ_API_KEY=your_key_here" >> .env
```

### Issue: "No vector store found"

**Solution**:
```bash
# Load documents
python main.py --mode load --data-dir ./data/raw

# Verify index was created
ls data/processed/
```

### Issue: Slow embedding generation

**Solutions**:
```python
# 1. Use GPU if available
config.embeddings.device = 'cuda'

# 2. Reduce chunk size
config.retrieval.chunk_size = 300

# 3. Use smaller embedding model
config.embeddings.model = 'all-MiniLM-L6-v2'
```

### Issue: Poor answer quality

**Solutions**:
```python
# 1. Increase retrieved documents
config.retrieval.top_k = 10

# 2. Adjust chunk overlap
config.retrieval.chunk_overlap = 100

# 3. Enable reflection
config.agent.enable_reflection = True

# 4. Adjust LLM temperature
config.llm.temperature = 0.1  # More focused
```

### Issue: Out of memory

**Solutions**:
```python
# 1. Reduce batch size
embeddings = model.embed_texts(texts, batch_size=16)

# 2. Process documents in chunks
for batch in chunks(documents, 100):
    retriever.load_documents(batch)

# 3. Use CPU instead of GPU
config.embeddings.device = 'cpu'
```

## Best Practices

### Document Preparation

1. **Clean text**: Remove unnecessary formatting
2. **Consistent format**: Use similar structure across documents
3. **Appropriate length**: Not too short or too long
4. **Metadata**: Include source information

```python
# Good document structure
"""
Title: Solar Power Technology

Introduction:
Solar power technology has advanced...

Key Concepts:
- Photovoltaic cells
- Solar thermal systems
...
"""
```

### Query Formulation

1. **Be specific**: "How do photovoltaic cells work?" vs "solar?"
2. **Use keywords**: Include important terms from your domain
3. **Complete questions**: Full sentences work better than fragments
4. **Context**: Provide context if needed

```python
# Good queries
"What are the main benefits of wind energy?"
"How does energy storage help integrate renewables?"
"Explain the photovoltaic effect in solar panels"

# Less effective
"wind"
"storage"
"solar"
```

### Performance Optimization

1. **Cache embeddings**: Reuse for repeated queries
2. **Batch operations**: Process multiple items together
3. **Appropriate top_k**: Balance speed vs accuracy
4. **Index persistence**: Save and load FAISS index

```python
# Save index after loading documents
retriever.load_documents(docs)
retriever.save_index()

# Load index on startup
if retriever.load_index():
    print("Index loaded successfully")
else:
    print("Loading documents...")
    retriever.load_documents(docs)
    retriever.save_index()
```

### Error Handling

```python
try:
    result = agent.invoke(state)
    print(result['answer'])
except Exception as e:
    logger.error(f"Query failed: {e}")
    # Fallback behavior
    print("Sorry, I couldn't process that question.")
```

### Monitoring

```python
# Track token usage
usage = llm_client.get_token_usage()
print(f"Tokens used: {usage['total_tokens']}")

# Monitor retrieval quality
for doc in retrieved_docs:
    print(f"Score: {doc['score']:.3f}")
    if doc['score'] < 0.5:
        logger.warning("Low relevance score")

# Check reflection scores
if result['reflection_score'] < 7.0:
    logger.warning("Low quality answer")
```

## Example Use Cases

### 1. Customer Support Bot

```python
# Load company documentation
retriever.load_documents([
    'docs/product_manual.txt',
    'docs/faq.txt',
    'docs/troubleshooting.txt'
])

# Process customer questions
customer_question = "How do I reset my password?"
result = agent.invoke(create_state(customer_question))
send_to_customer(result['answer'])
```

### 2. Research Assistant

```python
# Load research papers
retriever.load_documents([
    'papers/paper1.txt',
    'papers/paper2.txt',
    'papers/paper3.txt'
])

# Answer research questions
question = "What are the latest advances in solar cell efficiency?"
result = agent.invoke(create_state(question))
print(result['answer'])
```

### 3. Educational Tool

```python
# Load educational content
retriever.load_documents([
    'textbooks/chapter1.txt',
    'textbooks/chapter2.txt'
])

# Answer student questions
student_question = "Explain photosynthesis"
result = agent.invoke(create_state(student_question))
display_answer_with_sources(result)
```

## Next Steps

- Explore the [Architecture](ARCHITECTURE.md) for technical details
- Read [Contributing](CONTRIBUTING.md) to contribute
- Check [README](README.md) for quick reference
- Review [Technical Report](TECHNICAL_REPORT.md) for insights

## Support

- GitHub Issues: Report bugs
- Discussions: Ask questions
- Documentation: Check docs first
- Examples: See notebooks/

Happy querying! 🚀
