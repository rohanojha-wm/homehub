# HomeHub Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Browser / PWA                           │
│  (Android Chrome, Galaxy Tab A7, Desktop)                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP/HTTPS (LAN)
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  React Frontend                             │
│         (Vite + TypeScript + Tailwind)                      │
│  • Dashboard                                               │
│  • Task Management                                         │
│  • History & Settings                                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ REST API (JSON)
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  FastAPI Backend                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  API Layer (Routes)                                  │  │
│  │  • /api/auth                                         │  │
│  │  • /api/family-members                               │  │
│  │  • /api/tasks                                        │  │
│  │  • /api/occurrences                                  │  │
│  │  • /api/dashboard                                    │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│  ┌────────────────▼─────────────────────────────────────┐  │
│  │  Business Logic Services                            │  │
│  │  • Recurrence Engine                                 │  │
│  │  • Occurrence Generation                             │  │
│  │  • Completion Tracking                              │  │
│  └────────────────┬─────────────────────────────────────┘  │
│                   │                                         │
│  ┌────────────────▼─────────────────────────────────────┐  │
│  │  Data Layer (SQLAlchemy ORM)                        │  │
│  └────────────────┬─────────────────────────────────────┘  │
└───────────────────┼─────────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                    SQLite Database                           │
│  • family_members                                           │
│  • users                                                    │
│  • tasks                                                    │
│  • task_occurrences (with unique constraint)               │
│  • task_completion_history                                  │
└──────────────────────────────────────────────────────────────┘
```

## Database Schema

```
family_members
├── id (PK)
├── display_name
├── avatar_color
├── is_active
└── created_at

users
├── id (PK)
├── family_member_id (FK → family_members.id)
├── username (UNIQUE)
├── password_hash
├── role (admin/member)
├── is_active
└── created_at

tasks
├── id (PK)
├── title
├── description
├── assignment_type (individual/shared)
├── assigned_member_id (FK → family_members.id)
├── recurrence_type (daily/weekly/monthly/annual)
├── recurrence_config (JSON)
├── due_time
├── is_active
├── created_at
└── updated_at

task_occurrences
├── id (PK)
├── task_id (FK → tasks.id)
├── scheduled_date (YYYY-MM-DD)
├── due_at (datetime)
├── status (pending/completed)
├── completed_by_user_id (FK → users.id)
├── completed_at
├── created_at
└── UNIQUE(task_id, scheduled_date) ← Prevents duplicates

task_completion_history
├── id (PK)
├── task_occurrence_id (FK → task_occurrences.id)
├── action (completed/undone)
├── actor_user_id (FK → users.id)
└── timestamp
```

## Recurrence Engine Flow

```
1. User creates task with recurrence rule
   ↓
2. Backend stores task definition
   ↓
3. Recurrence engine generates occurrences:
   • Daily: Next 90 days
   • Weekly: Next 90 days (specified weekdays)
   • Monthly: Next 12 months (specified day)
   • Annual: Current + next year
   ↓
4. Check unique constraint (task_id, scheduled_date)
   ↓
5. Create occurrence only if not exists
   ↓
6. Dashboard queries trigger regeneration
   ↓
7. User completes occurrence
   • Update status
   • Record completion user + timestamp
   • Add to history
   ↓
8. Can undo completion
   • Reset status
   • Record undo action
```

## API Request Flow

```
Frontend Request
    ↓
axios interceptor adds JWT token
    ↓
FastAPI route handler
    ↓
Dependency: get_current_user (validates JWT)
    ↓
Business logic service
    ↓
SQLAlchemy ORM query
    ↓
SQLite database
    ↓
Response serialization (Pydantic)
    ↓
JSON response to frontend
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Ubuntu Homelab Server                     │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Docker Compose                                      │  │
│  │  ┌────────────────┐      ┌────────────────┐         │  │
│  │  │   Frontend     │      │    Backend     │         │  │
│  │  │  Container     │◄────►│   Container    │         │  │
│  │  │  (nginx:80)    │      │  (uvicorn:8000)│         │  │
│  │  └────────────────┘      └────────┬───────┘         │  │
│  │         ▲                          │                 │  │
│  └─────────┼──────────────────────────┼─────────────────┘  │
│            │                          │                      │
│            │                          │                      │
│  ┌─────────▼──────────────────────────▼─────────────────┐  │
│  │  Persistent Volume (SQLite database)                 │  │
│  └────────────────────────────────────────────────────────┘│
│                                                             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ LAN Only (No internet)
                         │
        ┌────────────────┼────────────────┐
        │                │                │
   ┌────▼────┐    ┌─────▼─────┐   ┌─────▼─────┐
   │ Android │    │  Galaxy   │   │  Desktop  │
   │ Phones  │    │  Tab A7   │   │  Browser  │
   └─────────┘    └───────────┘   └───────────┘
```

## Key Design Decisions

1. **Task vs. Occurrence Separation**
   - Task = recurring rule/definition
   - Occurrence = specific instance on a date
   - Prevents duplication, preserves history

2. **Unique Constraint**
   - `(task_id, scheduled_date)` ensures idempotency
   - Safe to regenerate occurrences multiple times

3. **On-Demand Generation**
   - Occurrences generated when dashboard is queried
   - No background scheduler needed
   - Simpler, more reliable

4. **JWT Authentication**
   - Stateless, works well with PWA
   - 24-hour token expiration
   - Simple username/password login

5. **Polling for Sync**
   - Dashboard refreshes every 30 seconds
   - Sufficient for 2-3 users on LAN
   - No WebSocket complexity

6. **SQLite + Docker Volume**
   - Simple, reliable for household use
   - Persistent storage via Docker volume
   - Easy backup (copy file)

7. **PWA Instead of Native App**
   - Installable from browser
   - No app store needed
   - Works on Android + tablet

---

**Architecture designed for simplicity, reliability, and local-first operation.** 🏠
