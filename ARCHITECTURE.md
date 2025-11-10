# Architecture Documentation

## System Overview

The RAG Q&A Agent is built with a modular, production-ready architecture that separates concerns and enables easy testing and maintenance.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Interface                        │
│  ┌──────────────────┐              ┌──────────────────┐    │
│  │  Streamlit UI    │              │  CLI Interface   │    │
│  └──────────────────┘              └──────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Workflow                        │
│  ┌──────┐    ┌──────────┐    ┌────────┐    ┌─────────┐   │
│  │ Plan │───▶│ Retrieve │───▶│ Answer │───▶│ Reflect │   │
│  └──────┘    └──────────┘    └────────┘    └─────────┘   │
│      │                                            │         │
│      └────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ LLM Client   │    │  Retriever   │    │  Evaluator   │
│   (Groq)     │    │   (FAISS)    │    │   (RAGAs)    │
└──────────────┘    └──────────────┘    └──────────────┘
                            │
                    ┌───────┴───────┐
                    ▼               ▼
            ┌──────────────┐ ┌──────────────┐
            │  Embeddings  │ │ Vector Store │
            │ (HuggingFace)│ │   (FAISS)    │
            └──────────────┘ └──────────────┘
```

## Component Details

### 1. Agent Layer (`src/agent/`)

**Purpose**: Orchestrates the RAG workflow using LangGraph

**Components**:
- `state.py`: Defines the agent state structure using TypedDict
- `nodes.py`: Implements the four workflow nodes
- `graph.py`: Constructs and compiles the LangGraph workflow

**Node Responsibilities**:

1. **Plan Node**
   - Analyzes user query
   - Determines if retrieval is needed
   - Extracts key concepts
   - Uses LLM for query understanding

2. **Retrieve Node**
   - Generates query embedding
   - Performs similarity search in FAISS
   - Retrieves top-k documents
   - Formats context for LLM

3. **Answer Node**
   - Constructs prompt with context
   - Calls Groq LLM
   - Generates answer with citations
   - Handles errors gracefully

4. **Reflect Node**
   - Evaluates answer quality
   - Scores on multiple dimensions
   - Determines if retry is needed
   - Provides feedback for improvement

### 2. Retrieval Layer (`src/retrieval/`)

**Purpose**: Handles document processing and similarity search

**Components**:

- `embeddings.py`: HuggingFace embedding model wrapper
  - Caches embeddings for efficiency
  - Supports batch processing
  - Normalizes vectors for cosine similarity

- `vector_store.py`: FAISS vector database
  - Efficient similarity search
  - Persistence to disk
  - Metadata management
  - Batch operations

- `retriever.py`: RAG retrieval orchestration
  - Document loading and chunking
  - Embedding generation
  - Query processing
  - Result formatting

**Data Flow**:
```
Documents → Chunking → Embedding → FAISS Index
                                        ↓
Query → Embedding → Similarity Search → Top-K Results
```

### 3. LLM Layer (`src/llm/`)

**Purpose**: Interfaces with Groq API for text generation

**Components**:

- `groq_client.py`: Groq API client
  - Retry logic with exponential backoff
  - Token usage tracking
  - Error handling
  - LangChain compatibility

**Features**:
- Configurable temperature and parameters
- Streaming support (future)
- Multiple model support
- Rate limiting

### 4. Evaluation Layer (`src/evaluation/`)

**Purpose**: Measures RAG system performance

**Components**:

- `ragas_eval.py`: RAGAs metrics
  - Context Precision
  - Context Recall
  - Faithfulness
  - Answer Relevancy

- `metrics.py`: Traditional NLP metrics
  - BLEU score
  - ROUGE scores (1, 2, L)
  - BERTScore

### 5. Utilities Layer (`src/utils/`)

**Purpose**: Cross-cutting concerns

**Components**:

- `config.py`: Configuration management
  - YAML config loading
  - Environment variable handling
  - Pydantic validation
  - Type safety

- `logger.py`: Logging setup
  - Structured logging
  - Multiple handlers
  - Log rotation
  - Performance tracking

### 6. UI Layer (`src/ui/`)

**Purpose**: User interaction

**Components**:

- `streamlit_app.py`: Web interface
  - Interactive Q&A
  - Settings panel
  - Conversation history
  - Document display

## Data Flow

### Query Processing Flow

```
1. User Input
   ↓
2. Plan Node
   - Analyze query
   - Determine retrieval need
   ↓
3. Retrieve Node (if needed)
   - Generate query embedding
   - Search FAISS index
   - Retrieve top-k documents
   ↓
4. Answer Node
   - Format prompt with context
   - Call Groq LLM
   - Generate answer
   ↓
5. Reflect Node (if enabled)
   - Evaluate answer quality
   - Score on multiple dimensions
   - Decide if retry needed
   ↓
6. Return to User
   - Answer
   - Retrieved documents
   - Reflection scores
```

### Document Indexing Flow

```
1. Load Documents
   - Read files from disk
   - Extract text content
   ↓
2. Chunk Documents
   - Split into chunks (500 chars)
   - Apply overlap (50 chars)
   - Preserve metadata
   ↓
3. Generate Embeddings
   - Batch process chunks
   - Use HuggingFace model
   - Normalize vectors
   ↓
4. Build FAISS Index
   - Add vectors to index
   - Store metadata
   - Save to disk
```

## State Management

The agent uses a TypedDict for state management:

```python
AgentState = {
    'query': str,              # User query
    'plan': str,               # Planning analysis
    'needs_retrieval': bool,   # Retrieval flag
    'retrieved_docs': List,    # Retrieved documents
    'context': str,            # Formatted context
    'answer': str,             # Generated answer
    'reflection_score': float, # Quality score
    'is_relevant': bool,       # Relevance flag
    'should_retry': bool,      # Retry flag
    'iteration': int,          # Current iteration
    'messages': List[str],     # Log messages
    'metadata': Dict           # Additional data
}
```

## Configuration Management

Configuration is hierarchical:

1. **Default values** in `config.yaml`
2. **Environment variables** override config
3. **Runtime parameters** override both

Example:
```yaml
# config.yaml
llm:
  temperature: 0.1

# .env
LLM_TEMPERATURE=0.2  # Overrides config

# Runtime
config.llm.temperature = 0.3  # Overrides both
```

## Error Handling Strategy

1. **API Errors**: Retry with exponential backoff
2. **Validation Errors**: Fail fast with clear messages
3. **Processing Errors**: Log and continue with degraded functionality
4. **Critical Errors**: Propagate to user with helpful context

## Performance Considerations

### Optimization Strategies

1. **Embedding Caching**: Cache embeddings to avoid recomputation
2. **Batch Processing**: Process multiple documents at once
3. **FAISS Indexing**: Use efficient similarity search
4. **Lazy Loading**: Load models only when needed
5. **Connection Pooling**: Reuse HTTP connections

### Scalability

- **Horizontal**: Multiple instances can share vector store
- **Vertical**: Increase resources for embedding/LLM
- **Caching**: Redis for distributed caching (future)
- **Queue**: Async processing for batch operations (future)

## Security Considerations

1. **API Keys**: Never commit to version control
2. **Input Validation**: Sanitize all user inputs
3. **Rate Limiting**: Prevent abuse
4. **Access Control**: Implement authentication (future)
5. **Data Privacy**: Handle sensitive data appropriately

## Testing Strategy

1. **Unit Tests**: Test individual components
2. **Integration Tests**: Test component interactions
3. **End-to-End Tests**: Test complete workflows
4. **Performance Tests**: Measure latency and throughput
5. **Evaluation Tests**: Measure answer quality

## Deployment Architecture

### Local Development
```
Developer Machine
├── Python Virtual Environment
├── Local FAISS Index
└── API Keys in .env
```

### Production (Future)
```
Load Balancer
├── App Server 1
├── App Server 2
└── App Server N
    ↓
Shared Vector Store (S3/NFS)
    ↓
External APIs (Groq, HuggingFace)
```

## Extension Points

The architecture supports easy extension:

1. **New Nodes**: Add to LangGraph workflow
2. **New Retrievers**: Implement retriever interface
3. **New LLMs**: Implement LLM client interface
4. **New Metrics**: Add to evaluation layer
5. **New UIs**: Use agent graph as backend

## Monitoring and Observability

1. **Logging**: Structured logs at all levels
2. **Metrics**: Token usage, latency, error rates
3. **Tracing**: LangSmith integration for workflow tracing
4. **Alerting**: Monitor for errors and performance issues (future)

## Future Enhancements

1. **Streaming Responses**: Real-time answer generation
2. **Multi-turn Conversations**: Maintain conversation context
3. **Hybrid Search**: Combine dense and sparse retrieval
4. **Fine-tuning**: Custom embedding models
5. **Multi-modal**: Support images and tables
6. **Distributed Processing**: Scale to large document collections
