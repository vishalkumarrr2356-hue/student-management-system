# Student Management System

A web-based application for managing student records. The frontend connects to a FastAPI backend to add, view, update, and delete students. A dashboard summarizes student counts, courses, and marks.

## Features

- Add, edit, and delete student records
- Search by student ID, name, or course
- View total students and unique courses
- Track average and highest marks
- Store student records in a JSON file

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, FastAPI, Pydantic
- **Storage:** JSON
- **API documentation:** Swagger UI

## Project Structure

```text
student-management-system/
├── fastapi-project/
│   ├── main.py
│   └── students.json
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```

## Getting Started

### 1. Start the backend

Install Python, then open a terminal in the `fastapi-project` folder.

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies and start FastAPI:

```bash
pip install fastapi uvicorn "pydantic[email]"
uvicorn main:app --reload
```

Keep this terminal running. Open `http://127.0.0.1:8000/docs` to explore the API.

### 2. Start the frontend

Open a second terminal in the `frontend` folder and run:

```bash
python -m http.server 5500
```

Open `http://127.0.0.1:5500` in your browser.

The frontend expects the API at `http://127.0.0.1:8000`. If you change the backend address, update the `API` constant in `script.js`. The backend must also allow requests from the frontend origin through CORS.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/student` | List all students |
| POST | `/create` | Add a student |
| PUT | `/update/{student_id}` | Update a student |
| DELETE | `/delete/{student_id}` | Delete a student |

## Intended Users

This project is designed for teachers and small educational institutions that need a simple way to manage student records and review marks.
