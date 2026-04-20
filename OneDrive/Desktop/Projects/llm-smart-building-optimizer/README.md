

## 🆓 **Open Source & Local AI**

This project uses **Ollama** to run LLMs locally, ensuring:
- **No API costs** - Completely free to run
- **Data privacy** - All data stays on your machine
- **Customizable models** - Choose from 100+ Ollama models
- **Offline capability** - Works without internet

### **Recommended Models:**
- `llama2`: Balanced performance (default)
- `mistral`: Efficient and fast
- `neural-chat`: Excellent for conversation
- `codellama`: Good for technical tasks

## 🔧 **Ollama Setup**

1. **Install Ollama:**
```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
Download from https://ollama.ai/download

    Pull a model:

bash

ollama pull llama2

    Start Ollama service:

bash

ollama serve

    Verify installation:

bash

curl http://localhost:11434/api/tags

text


## 🎯 **Key Advantages of Using Ollama:**

1. **Cost Effective**: No OpenAI API costs
2. **Privacy**: All data stays local
3. **Customizable**: Can fine-tune models
4. **Transparent**: Full control over model behavior
5. **Impressive to Recruiters**: Shows you can work with cutting-edge open-source tools

## 🚀 **To Get Started:**

1. **Clone and setup:**
```bash
git clone https://github.com/yourusername/smart-building-optimizer.git
cd smart-building-optimizer
chmod +x run.sh
./run.sh

    Or use Docker:

bash

docker-compose up --build

    Access the system:

    API: http://localhost:8000

    API Docs: http://localhost:8000/docs

    Streamlit Dashboard: http://localhost:8501