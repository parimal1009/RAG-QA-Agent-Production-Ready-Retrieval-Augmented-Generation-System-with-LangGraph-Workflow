# Contributing to RAG Q&A Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

Be respectful, inclusive, and professional in all interactions.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/rag-qa-agent.git`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `pip install -r requirements.txt`
5. Install dev dependencies: `pip install pytest black flake8 mypy`

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
```

Use prefixes:
- `feature/` for new features
- `fix/` for bug fixes
- `docs/` for documentation
- `refactor/` for code refactoring
- `test/` for test additions

### 2. Make Changes

Follow the coding standards below.

### 3. Test Your Changes

```bash
# Run tests
pytest tests/ -v

# Run specific test
pytest tests/test_retrieval.py -v

# Check coverage
pytest --cov=src tests/
```

### 4. Format Code

```bash
# Format with black
black src/ tests/

# Check with flake8
flake8 src/ tests/

# Type check with mypy
mypy src/
```

### 5. Commit Changes

Write clear, descriptive commit messages:

```bash
git commit -m "Add feature: implement hybrid search"
```

Good commit message format:
```
<type>: <subject>

<body>

<footer>
```

Types: feat, fix, docs, style, refactor, test, chore

### 6. Push and Create PR

```bash
git push origin feature/your-feature-name
```

Create a Pull Request with:
- Clear title and description
- Reference to related issues
- Screenshots (if UI changes)
- Test results

## Coding Standards

### Python Style

Follow PEP 8 and these guidelines:

```python
# Good: Type hints
def process_query(query: str, top_k: int = 5) -> List[Dict]:
    """Process a query and return results.
    
    Args:
        query: The user query
        top_k: Number of results to return
        
    Returns:
        List of result dictionaries
    """
    pass

# Good: Docstrings
class MyClass:
    """Brief description.
    
    Longer description if needed.
    
    Attributes:
        attr1: Description
        attr2: Description
    """
    pass

# Good: Error handling
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    raise

# Good: Logging
logger.info("Processing query", extra={"query": query})
```

### Code Organization

- Keep functions small and focused
- Use meaningful variable names
- Avoid deep nesting
- Extract complex logic into functions
- Use constants for magic numbers

### Testing

Write tests for:
- New features
- Bug fixes
- Edge cases
- Error conditions

```python
# Good test structure
def test_feature_name():
    # Arrange
    input_data = create_test_data()
    
    # Act
    result = function_under_test(input_data)
    
    # Assert
    assert result == expected_output
```

## Project Structure

When adding new features, follow the existing structure:

```
src/
├── agent/          # LangGraph workflow
├── retrieval/      # RAG components
├── llm/            # LLM integration
├── evaluation/     # Metrics
├── utils/          # Utilities
└── ui/             # User interface
```

## Documentation

Update documentation when:
- Adding new features
- Changing APIs
- Fixing bugs
- Improving performance

Documentation locations:
- Code: Docstrings
- API: README.md
- Architecture: ARCHITECTURE.md
- User guide: README.md

## Adding New Features

### New Node in Workflow

1. Add node function in `src/agent/nodes.py`
2. Update state in `src/agent/state.py` if needed
3. Add node to graph in `src/agent/graph.py`
4. Add tests in `tests/test_agent.py`
5. Update documentation

### New Retrieval Method

1. Create new file in `src/retrieval/`
2. Implement retriever interface
3. Add configuration options
4. Add tests
5. Update documentation

### New Evaluation Metric

1. Add metric to `src/evaluation/metrics.py`
2. Add tests
3. Update evaluation script
4. Document metric

## Testing Guidelines

### Unit Tests

Test individual components in isolation:

```python
def test_embedding_generation():
    model = EmbeddingModel(config)
    text = "Test sentence"
    embedding = model.embed_text(text)
    
    assert isinstance(embedding, np.ndarray)
    assert embedding.shape[0] == model.get_dimension()
```

### Integration Tests

Test component interactions:

```python
def test_retrieval_pipeline():
    retriever = RAGRetriever(config)
    retriever.load_documents(["test.txt"])
    results = retriever.retrieve("test query")
    
    assert len(results) > 0
    assert all('text' in r for r in results)
```

### Mocking

Use mocks for external dependencies:

```python
from unittest.mock import Mock

def test_with_mock_llm():
    mock_llm = Mock()
    mock_llm.generate.return_value = "Test response"
    
    # Test code using mock_llm
```

## Performance Guidelines

- Profile before optimizing
- Use appropriate data structures
- Cache expensive operations
- Batch process when possible
- Monitor memory usage

## Security Guidelines

- Never commit API keys
- Validate all inputs
- Sanitize user data
- Use parameterized queries
- Keep dependencies updated

## Review Process

PRs will be reviewed for:
- Code quality
- Test coverage
- Documentation
- Performance impact
- Security implications

## Questions?

- Open an issue for bugs
- Start a discussion for features
- Ask in PR comments for clarification

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
