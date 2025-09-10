# 🤖 HR Assistant Chatbot

An **AI-powered HR Assistant** built with **FastAPI (backend)** and **React + Vite (frontend)**.  
It helps HR teams quickly find employees using **natural language queries** such as:

- "Find Python developers with 3+ years experience"
- "Who has worked on healthcare projects?"
- "Suggest people for a React Native project"
- "Find developers who know both AWS and Docker"

---

## 🚀 Features
- **Natural Language Querying** – Search employees using human-like queries.
- **Semantic Search + Filtering** – Combines text similarity with structured filtering.
- **REST API** with FastAPI – Clean, documented, and async-ready.
- **Interactive Frontend** – Simple React/Vite-based chat interface.
- **Sample Employee Dataset** – 15+ employees with skills, experience, and availability.
- **Error Handling** – Graceful handling of empty queries, invalid inputs, etc.

---

## 🛠️ Tech Stack
### Backend
- [Python 3.10+](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [Pydantic](https://docs.pydantic.dev/)

### Frontend
- [React](https://react.dev/)
- [Vite](https://vitejs.dev/)
- [TailwindCSS](https://tailwindcss.com/)

---

## 📂 Project Structure

hr-assistant-project/
│── backend/ # FastAPI backend
│ ├── app.py # Main API application
│ ├── employees.json # Sample employee dataset
│ ├── requirements.txt # Python dependencies
│ └── .venv/ # Virtual environment (ignored in git)
│
│── frontend/ # React + Vite frontend
│ ├── src/ # React source code
│ ├── package.json # Frontend dependencies
│ └── node_modules/ # Installed dependencies (ignored in git)
│
└── README.md # Project documentation

# hr-assistant-project
hr-assistant-project
