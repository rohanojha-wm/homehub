# HomeHub

A private, local-first family task management dashboard designed for household use.

## Features

- 📋 Shared household task management
- 🔄 Recurring tasks (daily, weekly, monthly, annual)
- 👥 Family member assignment
- ✅ One-tap task completion
- 📱 PWA — installable on Android phones and tablets
- 🏠 LAN-only deployment — no cloud dependencies
- 🔒 Simple authentication

## Tech Stack

- **Frontend:** React + TypeScript + Vite + Tailwind CSS
- **Backend:** Python + FastAPI + SQLAlchemy + SQLite
- **Deployment:** Docker Compose

## Quick Start

### Local Development

1. **Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 -m app.seed        # Seed initial users
python3 -m app.generate_vapid  # Generate VAPID keys for push notifications
uvicorn app.main:app --reload --port 8000
```

2. **Frontend:**
```bash
cd frontend
npm install
npm run dev
```

3. **Access:** Open http://localhost:5173

**Default credentials:**
- Username: `admin`
- Password: `homehub123`

**⚠️ Important:** Change the default password after first login!

After logging in, you can:
- Create additional family members in Settings
- Create more user accounts for family members

### Docker Deployment

```bash
cd deployment
docker-compose up -d
```

Access at http://localhost:3000

## Project Structure

```
homehub/
├── frontend/          # React PWA
├── backend/           # FastAPI backend
├── deployment/        # Docker Compose configs
├── docs/              # PRD and implementation plan
└── README.md
```

## Documentation

- [PRD.md](docs/PRD.md) — Product requirements
- [IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) — Technical plan

## License

Private — Household use only
