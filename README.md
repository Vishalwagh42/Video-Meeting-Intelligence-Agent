# AI-Powered Video & Meeting Intelligence Agent

An AI-powered platform that transforms audio and video content into searchable, meaningful insights using Generative AI, speech recognition, embeddings, and Retrieval-Augmented Generation (RAG).

## 🚀 Project Overview

The AI-Powered Video & Meeting Intelligence Agent is an intelligent application designed to process audio and video recordings, generate transcripts, and allow users to interact with their content through context-aware question answering.

The system uses Large Language Models (LLMs), vector databases, and semantic search to retrieve relevant information from uploaded media content.

## ✨ Key Features

- **Audio & Video Processing:** Process audio and video files for transcription.
- **Speech-to-Text:** Convert speech into text using Faster-Whisper.
- **Video Downloading:** Extract video content using yt-dlp.
- **Media Processing:** Handle audio/video conversion using FFmpeg.
- **Text Chunking:** Split transcripts into smaller chunks for efficient retrieval.
- **Text Embeddings:** Generate semantic embeddings using Hugging Face.
- **Vector Database:** Store and retrieve transcript embeddings using ChromaDB.
- **Retrieval-Augmented Generation (RAG):** Retrieve relevant context before generating answers.
- **Context-Aware Q&A:** Ask questions about uploaded recordings and receive relevant answers.
- **LLM Integration:** Use Mistral AI for intelligent response generation.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | React.js, Streamlit |
| Speech Recognition | Faster-Whisper |
| Media Processing | FFmpeg, yt-dlp |
| LLM | Mistral AI |
| Framework | LangChain |
| Embeddings | Hugging Face |
| Vector Database | ChromaDB |
| API | REST API |

## 🏗️ System Architecture

1. **Input:** Upload audio/video files or provide supported video sources.
2. **Media Extraction:** Extract and process audio using FFmpeg and yt-dlp.
3. **Transcription:** Generate text transcripts using Faster-Whisper.
4. **Text Processing:** Split transcripts into smaller chunks.
5. **Embedding Generation:** Convert text chunks into vector embeddings.
6. **Vector Storage:** Store embeddings in ChromaDB.
7. **Retrieval:** Retrieve relevant transcript chunks based on user queries.
8. **Response Generation:** Pass retrieved context to the LLM.
9. **Output:** Generate context-aware answers for users.

## 📂 Project Structure

```text
Video-Meeting-Intelligence-Agent/
│
├── backend/
│   ├── app/
│   ├── downloads/
│   ├── vector_db/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── .gitignore
├── README.md
└── requirements.txt
```

*Note: Update the directory structure according to your actual repository.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Vishalwagh42/Video-Meeting-Intelligence-Agent.git
```

```bash
cd Video-Meeting-Intelligence-Agent
```

### 2. Backend Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the appropriate backend directory and configure the required environment variables.

Example:

```env
MISTRAL_API_KEY=your_mistral_api_key
```

Use your actual configuration and never commit your `.env` file to GitHub.

### 4. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend using the script configured in `package.json`.

## 🔐 Security

- Store API keys and credentials in environment variables.
- Never upload `.env` files to GitHub.
- Add sensitive configuration files to `.gitignore`.
- Use `.env.example` with placeholder values for configuration documentation.

## 🎯 Project Objectives

- Automate audio and video transcription.
- Make meeting content searchable and accessible.
- Enable semantic retrieval from large transcripts.
- Provide context-aware question answering.
- Reduce manual effort in reviewing lengthy recordings.

## 🔮 Future Enhancements

- Real-time meeting transcription.
- Speaker identification and diarization.
- Automatic meeting summaries.
- Action-item and key-decision extraction.
- Multi-language transcription support.
- Meeting analytics and insights dashboard.

## 👨‍💻 Author

**Vishal Wagh**

GitHub: https://github.com/Vishalwagh42

---

⭐ If you find this project useful, consider giving it a star!
