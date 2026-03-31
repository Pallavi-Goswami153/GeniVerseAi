GeniVerse AI

GeniVerse AI is a flexible, all-in-one Generative AI platform designed to help you learn faster, understand better, and create smarter.

Built with a modern stack — Python (FastAPI + LangChain) on the backend and React (Vite) on the frontend — it turns raw text or markdown into meaningful insights using powerful AI workflows powered by Google Gemini.

What You Can Do

GeniVerse isn’t just another AI tool — it’s like having multiple smart assistants working together:

Summarize Anything

Turn long articles, notes, or documentation into clean, easy-to-read bullet points in seconds.

Ask Questions (Context-Aware)

Chat with your content and get answers strictly based on your provided material.

Generate Quizzes

Create questions and answers instantly from your content, useful for revision and teaching.

Build Study Plans

Provide a topic and get a structured, beginner-friendly roadmap to guide your learning.

How It’s Built

GeniVerse uses a clean and modular architecture:

Backend: FastAPI, LangChain, Google Gemini API
Frontend: React (Vite), TypeScript
Design: Custom dark-mode UI with an AI agent-style experience
Getting Started

You can run GeniVerse locally in just a few steps. You’ll need two terminals — one for the backend and one for the frontend.

Prerequisites

Make sure you have:

Python 3.9 or higher
Node.js 18 or higher
A Google Gemini API key: https://aistudio.google.com/
Backend Setup (FastAPI)

Open a terminal in the project root:

# Create a virtual environment
python -m venv venv

# Activate it
# Windows:
.\venv\Scripts\Activate.ps1

# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
Configure Environment Variables
Copy .env.example → .env
Add your API key:
GOOGLE_API_KEY="your-api-key-here"
GEMINI_MODEL="gemini-2.5-flash"
Run the backend server
uvicorn api:app --reload

Backend will be available at:
http://127.0.0.1:8000

Frontend Setup (React)

Open a second terminal:

cd frontend
npm install
npm run dev

Frontend will be available at:
http://localhost:5173

Optional: Run the Terminal CLI

If you prefer working in the terminal:

python app.py
Why GeniVerse?

GeniVerse helps you work with information more efficiently by making it easier to summarize, understand, and learn from content.

It is designed to save time, improve clarity, and support structured learning workflows.