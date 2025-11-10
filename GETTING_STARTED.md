# Getting Started with RAG Q&A Agent

Welcome! This guide will help you get up and running with the RAG Q&A Agent in just a few minutes.

## Prerequisites

Before you begin, make sure you have:

1. **Python 3.9 or higher** installed
   - Check: `python --version`
   - Download: https://www.python.org/downloads/

2. **Groq API Key** (free)
   - Sign up: https://console.groq.com
   - Create API key in dashboard
   - Keep it handy for setup

3. **Git** (optional, for cloning)
   - Check: `git --version`
   - Download: https://git-scm.com/downloads

## Installation Methods

### Method 1: Quick Start (Recommended)

**Windows:**
```bash
quickstart.bat
```

**Linux/Mac:**
```bash
chmod +x quickstart.sh
./quickstart.sh
```

This script will:
- Create virtual environment
- Install all dependencies
- Setup configuration
- Load sample documents
- Prepare the system

### Method 2: Manual Installation

**Step 1: Create Virtual Environment**
```bash
# Create environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

**Step 2: Install Dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Step 3: Configure Environment**
```bash
# Copy template
cp .env.example .env

# Edit .env file and add your Groq API key
# Windows: notepad .env
# Linux/Mac: nano .env
```

Add this line to `.env`:
```
GROQ_API_KEY=your_actual_api_key_here
```

**Step 4: Load Documents**
```bash
python main.py --mode load
```

## First Run

### Option 1: Interactive Mode (Terminal)

```bash
python main.py --mode interactive
```

You'll see:
```
================================
RAG Q&A Agent - Interactive Mode
================================
Type 'quit' or 'exit' to stop

🤔 Your question: 
```

Try asking:
```
What is renewable energy?
```

You'll get:
```
⚙️  Processing...

🤖 Answer:
Renewable energy is energy derived from natural sources that are 
replenished at a higher rate than they are consumed...

📊 Quality Score: 8.5/10
✓ Relevant: True

📚 Retrieved 5 documents
  1. renewable_energy_overview.txt (score: 0.892)
  2. solar_power_technology.txt (score: 0.756)
```

### Option 2: Web Interface (Browser)

```bash
python main.py --mode ui
```

Or directly:
```bash
streamlit run src/ui/streamlit_app.py
```

Open your browser to: http://localhost:8501

## Your First Query

Let's try a complete example:

**1. Start the agent:**
```bash
python main.py --mode interactive
```

**2. Ask a question:**
```
🤔 Your question: How do solar panels work?
```

**3. Review the answer:**
The agent will:
- Analyze your question (Plan)
- Search for relevant documents (Retrieve)
- Generate an answer (Answer)
- Evaluate the quality (Reflect)

**4. Try more questions:**
```
What are the benefits of wind energy?
How does energy storage help with renewables?
Explain photovoltaic technology
```

## Understanding the Output

When you ask a question, you'll see:

```
🤖 Answer:
[The generated answer with context and citations]

📊 Quality Score: 8.5/10
[How good the agent thinks the answer is]

✓ Relevant: True
[Whether the answer addresses your question]

📚 Retrieved 5 documents
[Which documents were used]
  1. source.txt (score: 0.892)
  [Relevance score: higher is better]
```

## Common First-Time Issues

### Issue 1: "GROQ_API_KEY not found"

**Solution:**
```bash
# Check if .env exists
ls .env

# If not, create it
cp .env.example .env

# Edit and add your key
# Windows: notepad .env
# Linux/Mac: nano .env
```

### Issue 2: "No vector store found"

**Solution:**
```bash
# Load the documents
python main.py --mode load --data-dir ./data/raw
```

### Issue 3: "Module not found"

**Solution:**
```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue 4: Port already in use (Streamlit)

**Solution:**
```bash
# Use a different port
streamlit run src/ui/streamlit_app.py --server.port 8502
```

## Next Steps

### 1. Explore the Web UI

```bash
python main.py --mode ui
```

Features to try:
- Adjust "Top K Documents" slider
- Change "Temperature" for creativity
- Toggle "Enable Reflection"
- View retrieved documents
- Check conversation history

### 2. Try Different Questions

**Basic questions:**
- "What is renewable energy?"
- "How do solar panels work?"

**Specific questions:**
- "What are the efficiency rates of modern solar cells?"
- "How does pumped hydroelectric storage work?"

**Comparative questions:**
- "What's the difference between onshore and offshore wind?"
- "Compare solar thermal and photovoltaic systems"

### 3. Run Evaluation

```bash
python evaluate.py
```

This will:
- Test the agent on sample questions
- Calculate quality metrics
- Generate a report

### 4. Add Your Own Documents

**Step 1: Add documents to data/raw/**
```bash
# Copy your .txt files
cp your_document.txt data/raw/
```

**Step 2: Reload the index**
```bash
python main.py --mode load
```

**Step 3: Query your documents**
```bash
python main.py --mode interactive
```

### 5. Customize Configuration

Edit `config/config.yaml`:

```yaml
# Make answers more creative
llm:
  temperature: 0.7  # Default: 0.1

# Retrieve more documents
retrieval:
  top_k: 10  # Default: 5

# Disable reflection for faster responses
agent:
  enable_reflection: false  # Default: true
```

## Learning Path

### Beginner
1. ✅ Complete this getting started guide
2. ✅ Try the interactive mode
3. ✅ Explore the web UI
4. ✅ Ask various questions
5. ✅ Review the answers and sources

### Intermediate
1. 📖 Read the [README.md](README.md)
2. 📖 Study the [USAGE_GUIDE.md](USAGE_GUIDE.md)
3. 🔧 Customize configuration
4. 📝 Add your own documents
5. 🧪 Run evaluations

### Advanced
1. 📖 Read [ARCHITECTURE.md](ARCHITECTURE.md)
2. 💻 Study the source code
3. 🧪 Write custom tests
4. 🔧 Extend functionality
5. 🤝 Contribute improvements

## Example Session

Here's a complete example session:

```bash
# 1. Activate environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Start interactive mode
python main.py --mode interactive

# 3. Ask questions
🤔 Your question: What is renewable energy?
[Answer appears...]

🤔 Your question: How efficient are modern solar panels?
[Answer appears...]

🤔 Your question: What are the challenges with wind energy?
[Answer appears...]

# 4. Exit
🤔 Your question: quit

Goodbye! 👋
```

## Tips for Best Results

### 1. Ask Clear Questions
✅ Good: "How do photovoltaic cells convert sunlight to electricity?"
❌ Less effective: "solar"

### 2. Be Specific
✅ Good: "What are the main types of energy storage systems?"
❌ Less effective: "storage"

### 3. Use Complete Sentences
✅ Good: "What are the benefits of wind energy?"
❌ Less effective: "wind benefits"

### 4. Provide Context When Needed
✅ Good: "In the context of renewable energy, what is capacity factor?"
❌ Less effective: "capacity factor"

## Getting Help

### Documentation
- **Quick Reference**: [README.md](README.md)
- **Detailed Usage**: [USAGE_GUIDE.md](USAGE_GUIDE.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Technical Details**: [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)

### Troubleshooting
- Check [README.md](README.md) Troubleshooting section
- Review [USAGE_GUIDE.md](USAGE_GUIDE.md) for common issues
- Search existing GitHub issues

### Community
- GitHub Issues: Report bugs
- GitHub Discussions: Ask questions
- Examples: Check `notebooks/exploration.ipynb`

## What's Next?

Now that you're set up, you can:

1. **Explore**: Try different questions and see how the agent responds
2. **Customize**: Adjust settings to match your needs
3. **Extend**: Add your own documents and knowledge
4. **Evaluate**: Run evaluations to measure performance
5. **Contribute**: Improve the project and share your enhancements

## Quick Reference Card

```bash
# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add GROQ_API_KEY

# Load documents
python main.py --mode load

# Run interactive mode
python main.py --mode interactive

# Run web UI
python main.py --mode ui

# Run evaluation
python evaluate.py

# Run tests
pytest tests/ -v
```

## Success Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Groq API key configured
- [ ] Documents loaded
- [ ] First query successful
- [ ] Web UI accessible
- [ ] Evaluation runs successfully

## Congratulations! 🎉

You're now ready to use the RAG Q&A Agent. Start asking questions and exploring the capabilities of this powerful system!

For more advanced usage, check out:
- [USAGE_GUIDE.md](USAGE_GUIDE.md) - Detailed usage instructions
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [CONTRIBUTING.md](CONTRIBUTING.md) - How to contribute

Happy querying! 🚀
