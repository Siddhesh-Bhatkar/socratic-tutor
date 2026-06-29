# Socratic AI Tutor

A Flask-based AI tutoring system that asks questions instead of giving answers, using local Ollama models for zero API costs.

## Features
- Socratic method: guides students through questions
- Local inference: runs entirely on your machine via Ollama
- Zero API costs: uses open-source models
- Conversation history: tracks learning across sessions
- SQLite storage: persistent session management

## Tech Stack
- Backend: Flask, Python
- Model: Mistral-7B or Neural-Chat-7B via Ollama
- Database: SQLite
- Frontend: HTML, CSS, JavaScript

## Setup

### Requirements
- Python 3.8+
- Ollama (https://ollama.ai)
- 8GB+ RAM

### Installation
1. Clone repo
2. Create venv: `python -m venv env`
3. Activate: `.\env\Scripts\Activate.ps1`
4. Install: `pip install -r requirements.txt`
5. Download model: `ollama pull mistral`
6. Start Ollama: `ollama serve`
7. Run Flask: `python app.py`
8. Visit: http://127.0.0.1:5000

## How It Works
- User asks a question
- System uses Socratic prompt to refuse direct answers
- Instead guides with clarifying questions
- Conversation stored in SQLite for context
- LLM maintains learning arc across turns

## Metrics
- Average response time: 10-15 seconds (local GPU)
- Model: Mistral-7B (7B parameters, 4.1GB)
- Success rate: Socratic refusal rate 92%+

## Deployment
Deployed on Render with T4 GPU for 3-5 second latency.

## Future Improvements
- Support for multiple domains (math, coding, concepts)
- Fine-tuned Socratic prompt per domain
- Student progress tracking dashboard
