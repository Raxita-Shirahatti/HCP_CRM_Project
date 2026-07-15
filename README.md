<<<<<<< HEAD
# AI-First CRM – HCP Log Interaction Screen

A split-screen CRM application for pharma field sales reps. The **left panel** shows the Log Interaction Form and the **right panel** is an AI Assistant chat. The form is controlled exclusively through the AI — you never fill it manually.

Built with **React + Redux**, **FastAPI**, **LangGraph**, and **Groq LLM**.

---

## What It Does

- Talk to the AI assistant in plain English to log a meeting with a doctor
- The AI automatically fills the form fields (name, date, sentiment, materials, etc.)
- You can correct any field just by telling the AI
- AI suggests follow-up actions after every interaction
- Summarizes long notes into concise CRM entries
- Retrieves history of past interactions with any HCP

---

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── graph.py        ← LangGraph agent (ReAct loop)
│   │   │   └── tools.py        ← All 5 LangGraph tools
│   │   ├── routers/
│   │   │   ├── chat.py         ← /chat API endpoint
│   │   │   └── interactions.py ← CRUD /interactions endpoints
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── InteractionForm/  ← Left panel (form)
    │   │   └── AIAssistant/      ← Right panel (chat)
    │   ├── pages/
    │   ├── store/                ← Redux state management
    │   ├── App.jsx
    │   └── index.jsx
    ├── index.html
    ├── vite.config.js
    └── package.json
```

---

## The 5 LangGraph Tools

| # | Tool | What It Does |
|---|------|-------------|
| 1 | `log_interaction` | Extracts HCP name, date, sentiment, materials, topics from natural language and fills the form |
| 2 | `edit_interaction` | Updates only the specific fields you mention, leaves everything else unchanged |
| 3 | `suggest_followup` | Generates 3–5 AI follow-up action recommendations for the sales rep |
| 4 | `summarize_interaction` | Condenses long verbose notes into concise CRM-ready summaries |
| 5 | `get_interaction_history` | Retrieves and narrates all past interactions with a specific HCP |

---

## Step 1 — Install Prerequisites

You need to install these before anything else.

### 1.1 Python 3.11+
- Download from: https://www.python.org/downloads/
- During installation, check **"Add Python to PATH"**
- Verify: open PowerShell and run `python --version`

### 1.2 Node.js 18+
- Download from: https://nodejs.org/en/download
- Choose the **LTS** version
- Verify: open PowerShell and run `node --version`

### 1.3 PostgreSQL 18
- Download the installer from: https://www.postgresql.org/download/windows
- Click **"Download the installer"** (EDB installer)
- Run the `.exe` file
- During installation:
  - Select components: ✅ PostgreSQL Server ✅ pgAdmin 4 ✅ Command Line Tools
  - Keep default port: **5432**
  - Set a password for the `postgres` user — **write this down, you will need it**
  - Keep everything else default
- After install, add PostgreSQL to PATH:
  1. Press **Win + S** → search "Environment Variables"
  2. Click "Edit the system environment variables"
  3. Click "Environment Variables..."
  4. Under "System variables" → find "Path" → click "Edit"
  5. Click "New" → paste: `C:\Program Files\PostgreSQL\18\bin`
  6. Click OK → OK → OK
  7. Open a new PowerShell and run `psql --version` to verify

---

## Step 2 — Get a Groq API Key

1. Go to https://console.groq.com
2. Sign up for a free account
3. Click **"API Keys"** in the left sidebar
4. Click **"Create API Key"**
5. Give it a name (e.g. "hcp-crm")
6. Copy the key — it starts with `gsk_...`
7. **Save it somewhere safe** — you won't be able to see it again

---

## Step 3 — Set Up the Database

Open PowerShell and run these commands. Replace `YOUR_POSTGRES_PASSWORD` with the password you set during PostgreSQL installation.

**Create the database and user:**
```powershell
$env:PGPASSWORD="YOUR_POSTGRES_PASSWORD"; & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "CREATE DATABASE hcp_crm;"
```
```powershell
$env:PGPASSWORD="YOUR_POSTGRES_PASSWORD"; & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "CREATE USER hcp_user WITH PASSWORD 'hcp_pass';"
```
```powershell
$env:PGPASSWORD="YOUR_POSTGRES_PASSWORD"; & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE hcp_crm TO hcp_user;"
```
```powershell
$env:PGPASSWORD="YOUR_POSTGRES_PASSWORD"; & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d hcp_crm -c "GRANT ALL ON SCHEMA public TO hcp_user; ALTER DATABASE hcp_crm OWNER TO hcp_user;"
```

Each command should print `CREATE DATABASE`, `CREATE ROLE`, `GRANT` — that means it worked.

---

## Step 4 — Configure the Backend

Navigate to the backend folder:
```powershell
cd path\to\project\backend
```

Copy the example environment file:
```powershell
copy .env.example .env
```

Open `backend\.env` in any text editor (Notepad, VS Code, etc.) and fill it in:
```
GROQ_API_KEY=gsk_your_actual_groq_key_here
DATABASE_URL=postgresql+asyncpg://hcp_user:hcp_pass@localhost:5432/hcp_crm
SYNC_DATABASE_URL=postgresql://hcp_user:hcp_pass@localhost:5432/hcp_crm
```

Replace `gsk_your_actual_groq_key_here` with the key you copied in Step 2.

---

## Step 5 — Start the Backend

In PowerShell, navigate to the backend folder and run:

```powershell
cd path\to\project\backend
```

Create a virtual environment:
```powershell
python -m venv venv
```

Activate it:
```powershell
venv\Scripts\activate
```

You should see `(venv)` at the start of your terminal prompt.

Install dependencies:
```powershell
pip install -r requirements.txt --only-binary=:all:
```

Start the server:
```powershell
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO: Application startup complete.
```

Verify it works — open this URL in your browser:
```
http://localhost:8000/health
```
It should show: `{"status":"ok"}`

API documentation is available at: http://localhost:8000/docs

---

## Step 6 — Start the Frontend

**Open a second PowerShell window** (keep the backend running in the first one).

Navigate to the frontend folder:
```powershell
cd path\to\project\frontend
```

Install dependencies:
```powershell
npm install
```

Start the app:
```powershell
npm start
```

Your browser will open automatically at: http://localhost:3000

---

## Step 7 — Test All 5 Tools

Once both backend and frontend are running, use these prompts in the AI chat panel:

### Tool 1 — Log Interaction
> Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive and I shared the brochures.

**What happens:** Form fills automatically — HCP Name, Date, Sentiment, Materials Shared all populate.

### Tool 2 — Edit Interaction
> Sorry, the name was actually Dr. John and the sentiment was negative.

**What happens:** Only the name and sentiment update. Everything else stays the same.

### Tool 3 — Suggest Follow-ups
> Suggest follow-up actions for my meeting with Dr. John about product X.

**What happens:** AI generates 3–5 follow-up tasks, they appear in the Follow-up Actions field and AI Suggested Follow-ups list.

### Tool 4 — Summarize Interaction
> Summarize: We had a very long discussion about product Y clinical trials. Dr. Patel was extremely interested in the safety profile and asked multiple questions about dosing and side effects. She mentioned she would consider prescribing it after reviewing the data sheet. I left behind the trial summary brochure and two sample packs.

**What happens:** Topics Discussed, Outcomes, and Follow-up Actions fields are filled with concise summaries.

### Tool 5 — Get Interaction History
> Show me all past interactions with Dr. Smith.

**What happens:** AI responds with a narrative summary of all previous logged interactions with that HCP.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `psql` not recognized | Add `C:\Program Files\PostgreSQL\18\bin` to PATH and open a new terminal |
| `permission denied for schema public` | Run the GRANT command in Step 3 |
| `pip install` fails with compiler error | Add `--only-binary=:all:` to the pip command |
| Backend shows `model decommissioned` error | The model name in `tools.py` and `graph.py` needs updating — use `llama-3.1-8b-instant` |
| Rate limit error (429) | You've used Groq's free daily token limit. Wait 24 hours or upgrade at https://console.groq.com/settings/billing |
| Frontend blank white page | Check browser console (F12) for errors. Make sure backend is running on port 8000 |
| `Failed to connect to AI assistant` | Make sure the backend is running (`uvicorn app.main:app --reload --port 8000`) |
| Port 8000 already in use | Run `uvicorn app.main:app --reload --port 8001` and update `VITE_API_URL=http://localhost:8001` in frontend |

---

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your Groq API key | `gsk_abc123...` |
| `DATABASE_URL` | Async PostgreSQL URL for SQLAlchemy | `postgresql+asyncpg://hcp_user:hcp_pass@localhost:5432/hcp_crm` |
| `SYNC_DATABASE_URL` | Sync PostgreSQL URL | `postgresql://hcp_user:hcp_pass@localhost:5432/hcp_crm` |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit, Vite, CSS Modules |
| Backend | Python, FastAPI, SQLAlchemy (async) |
| AI Agent | LangGraph (ReAct), LangChain |
| LLM | Groq — llama-3.1-8b-instant |
| Database | PostgreSQL 18 |
| Font | Google Inter |
=======
# HCP_CRM_Project
>>>>>>> d9bc777ad107b099ebcdb6ca58a40770a9c352f7
