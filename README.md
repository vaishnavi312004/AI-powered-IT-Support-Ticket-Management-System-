<<<<<<< HEAD
# AI-Powered Support Ticket Management System

Enterprise-grade full-stack IT support platform with AI-assisted categorization, sentiment-aware prioritization, strict backend workflow controls, and role-based dashboards.

## Tech Stack

- Backend: FastAPI, SQLAlchemy, PostgreSQL, JWT, RBAC
- AI/ML: Scikit-learn (TF-IDF + Logistic Regression), TextBlob, Joblib, Jupyter Notebook
- Frontend: React + Vite, Axios, Recharts
- DevOps: Docker Compose, .env configuration

## Roles

- User: register/login, create ticket, view own tickets only
- Agent: view open queue + assigned tickets, claim one ticket, update own ticket statuses
- Admin: view users, all tickets, analytics dashboard

## Strict Backend Lifecycle

- New ticket is always created as OPEN and unassigned
- Claim endpoint atomically locks one OPEN unassigned ticket to one agent
- Claimed ticket moves to IN_PROGRESS
- Only assigned agent can close ticket
- Admin cannot directly work on tickets

## Dynamic Analytics

- Tickets solved per agent
- Workload distribution
- Daily/weekly/monthly ticket trends
- Average resolution time

## Project Structure

- backend: FastAPI app
- frontend: React app
- ml: training script + notebook

## Localhost Setup On Any PC

### Prerequisites

1. Install Python 3.12+.
2. Install Node.js 20+ (or 22 LTS).
3. Install PostgreSQL 16+ and create a database.

### 1) Clone Project

1. Open terminal in your target folder.
2. Clone and enter project:
   - git clone <your-repo-url>
   - cd "ampcus ticket"

### 2) Configure Backend

1. Go to backend folder:
   - cd backend
2. Create virtual environment:
   - python -m venv .venv
3. Activate environment:
   - Windows PowerShell: .\.venv\Scripts\Activate.ps1
   - Windows CMD: .venv\Scripts\activate.bat
4. Install backend dependencies:
   - pip install -r requirements.txt
5. Copy env template and update values:
   - copy .env.example .env
6. Edit .env and set:
   - SECRET_KEY to a real secret
   - DATABASE_URL to your local PostgreSQL
   - Example: postgresql+psycopg://postgres:your_password@localhost:5432/ticket_db
7. Start backend:
   - uvicorn app.main:app --reload

### 3) Configure Frontend

1. Open a new terminal.
2. Go to frontend folder:
   - cd frontend
3. Install dependencies:
   - npm install
4. Start frontend:
   - npm run dev
5. Open:
   - http://localhost:5173

### 4) Optional AI Model Training

1. Open another terminal.
2. Run:
   - cd ml
   - python train_model.py

## Docker Run

1. Update backend/.env SECRET_KEY.
2. Run:
   - docker compose up --build
3. Open frontend at http://localhost:5173.

## Existing Database Upgrades

The backend startup now runs lightweight additive migrations for existing databases before `create_all`.
It adds missing columns used by profile and ticket-resolution features without dropping data.

Currently patched automatically:
- `users.phone_number`
- `users.address`
- `users.date_of_birth`
- `users.profile_picture`
- `tickets.resolution_notes`

## Key Endpoints

- POST /api/v1/auth/register
- POST /api/v1/auth/login
- GET /api/v1/auth/me
- POST /api/v1/tickets
- GET /api/v1/tickets
- POST /api/v1/tickets/{ticket_id}/claim
- PATCH /api/v1/tickets/{ticket_id}/status
- GET /api/v1/admin/users
- GET /api/v1/admin/analytics
- POST /api/v1/chatbot/ticket
=======
# AI-powered-IT-Support-Ticket-Management-System-
>>>>>>> 5a9f7fa8a00a4de01319164deb308db88f2a2c23
