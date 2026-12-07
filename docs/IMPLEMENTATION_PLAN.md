# HomeHub — Technical Implementation & Project Plan

**Version:** 1.0  
**Status:** Draft  
**Target:** Working MVP deployed on household homelab

## 1. Project Strategy

Build HomeHub incrementally, validating the household workflow before introducing advanced features.

The implementation shall prioritize:
1. Correct task and recurrence behavior.
2. Simple mobile UX.
3. Reliable synchronization.
4. Secure LAN deployment.
5. Maintainable architecture.
6. Future local AI integration.

## 2. Technology Stack

### Frontend
- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- PWA support.
- Responsive layout.

### Backend
- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- SQLite.

### Infrastructure
- Ubuntu homelab.
- Docker Compose.
- LAN-only access.
- Ollama for future AI integration.

### Testing
- Pytest for backend.
- Vitest for frontend.
- Playwright for end-to-end testing.

## 3. Proposed Architecture

Browser / PWA  
    |  
    | HTTPS or LAN HTTP during initial development  
    |  
React Frontend  
    |  
FastAPI REST API  
    |  
Business Logic Services  
    |  
SQLite Database

Future AI extension:

FastAPI  
    |  
AI Task Service  
    |  
Ollama  
    |  
Qwen 2.5 Coder 32B

The MVP shall not depend on the AI service.

## 4. Backend Modules

### Authentication Module
Responsibilities:
- Authenticate family members.
- Manage user sessions.
- Restrict administrative actions.

### Task Module
Responsibilities:
- Task CRUD.
- Task assignment.
- Shared task configuration.
- Task activation/deactivation.

### Recurrence Module
Responsibilities:
- Interpret recurrence rules.
- Generate task occurrences.
- Prevent duplicate occurrences.
- Support timezone-aware schedules.

### Completion Module
Responsibilities:
- Mark task occurrences complete.
- Record completion user and timestamp.
- Undo completion.
- Maintain history.

### Dashboard Module
Responsibilities:
- Retrieve today's tasks.
- Retrieve weekly, monthly, and annual tasks.
- Calculate completion progress.
- Provide upcoming task information.

## 5. Database Design

### family_members
- id
- display_name
- avatar_color
- is_active
- created_at

### users
- id
- family_member_id
- username
- password_hash
- role
- is_active

### tasks
- id
- title
- description
- assignment_type
- assigned_member_id
- recurrence_type
- recurrence_config
- due_time
- is_active
- created_at
- updated_at

### task_occurrences
- id
- task_id
- scheduled_date
- due_at
- status
- completed_by_user_id
- completed_at
- created_at

### task_completion_history
- id
- task_occurrence_id
- action
- actor_user_id
- timestamp

Important design decision:

A task definition and a task occurrence are separate entities.

The recurring task definition describes the responsibility. The occurrence represents a specific instance of that responsibility.

A unique constraint shall prevent duplicate occurrences for the same task and scheduled period.

## 6. API Design

Initial REST API endpoints:

### Authentication
- POST /api/auth/login
- POST /api/auth/logout
- GET /api/auth/me

### Family Members
- GET /api/family-members
- POST /api/family-members
- PUT /api/family-members/{id}
- DELETE /api/family-members/{id}

### Tasks
- GET /api/tasks
- POST /api/tasks
- GET /api/tasks/{id}
- PUT /api/tasks/{id}
- DELETE /api/tasks/{id}

### Task Occurrences
- GET /api/occurrences
- GET /api/occurrences/today
- GET /api/occurrences/history
- POST /api/occurrences/{id}/complete
- POST /api/occurrences/{id}/undo

### Dashboard
- GET /api/dashboard

All endpoints shall validate authentication and authorization.

## 7. Recurrence Engine

The recurrence engine is a critical component.

### Daily
Create one occurrence for each configured day.

### Weekly
Create occurrences on configured weekdays.

### Monthly
Create occurrences on a configured day or an explicit month-end policy.

### Annual
Create occurrences on a configured month and day.

### Timezone
The application shall use America/Chicago as the household timezone.

### Idempotency
The recurrence engine shall:
- Generate only missing occurrences.
- Use a unique database constraint.
- Safely rerun after application restarts.
- Avoid duplicate generation during concurrent requests.

### Task Editing
Changing a recurrence rule shall affect future occurrences.

Historical completed occurrences shall remain intact.

## 8. Frontend Design

### Primary Dashboard
- Today's checklist.
- Weekly checklist.
- Monthly checklist.
- Annual checklist.
- Progress indicators.
- Task assignment indicators.

### Task Management Screen
- Create task.
- Edit task.
- Set recurrence.
- Assign member.
- Configure shared responsibility.

### History Screen
- Completed tasks.
- Completion dates.
- Completion attribution.

### Settings Screen
- Family members.
- Authentication.
- Household timezone.
- Application configuration.

### Tablet Mode
- Landscape layout.
- Large touch targets.
- Simplified navigation.
- High visibility task cards.
- Optional kiosk presentation.

## 9. Development Phases

### Phase 0 — Project Setup
Tasks:
- Create Git repository.
- Initialize frontend.
- Initialize backend.
- Configure Docker Compose for local development.
- Configure environment variables.
- Establish linting and testing.

Deliverable: A running frontend and backend skeleton.

### Phase 1 — Database and API
Tasks:
- Implement database models.
- Implement migrations.
- Implement authentication.
- Implement task CRUD.
- Implement family member management.
- Implement API validation.

Deliverable: Working backend with API documentation.

### Phase 2 — Task Recurrence Engine
Tasks:
- Implement recurrence rules.
- Implement occurrence generation.
- Implement idempotency.
- Implement completion and undo.
- Implement completion history.
- Add unit tests for recurrence edge cases.

Deliverable: Reliable recurring task backend.

### Phase 3 — Dashboard UI
Tasks:
- Build responsive dashboard.
- Build task cards.
- Build completion controls.
- Build task creation form.
- Build assignment controls.
- Build recurrence configuration.
- Build history screen.

Deliverable: Usable frontend connected to backend.

### Phase 4 — Synchronization and PWA
Tasks:
- Implement dashboard refresh.
- Add polling-based synchronization.
- Add disconnected state indicator.
- Configure PWA manifest.
- Configure service worker.
- Test Android installation.
- Validate tablet landscape layout.

Deliverable: Shared installable application.

### Phase 5 — Testing and Hardening
Tasks:
- Unit testing.
- API integration testing.
- End-to-end testing.
- Authentication testing.
- Recurrence edge-case testing.
- Server restart testing.
- Database backup and restoration testing.

Deliverable: MVP ready for family use.

### Phase 6 — Homelab Deployment
Tasks:
- Create production Docker Compose configuration.
- Configure persistent database storage.
- Configure LAN access.
- Configure service restart policy.
- Configure backup inclusion.
- Deploy to Ubuntu homelab.
- Test from Android phones and Galaxy Tab A7.

Deliverable: HomeHub running on the household LAN.

### Phase 7 — AI Enhancement
Tasks:
- Create AI task interpretation service.
- Connect to Ollama.
- Define structured task output schema.
- Implement user confirmation workflow.
- Add natural-language task creation.
- Add AI weekly summaries.

Deliverable: Local AI-assisted household management.

## 10. Estimated Timeline

Assuming development during personal time:

| Phase | Estimate |
|---|---:|
| Project setup | 1 day |
| Database/API | 2–3 days |
| Recurrence engine | 2–3 days |
| Dashboard UI | 3–4 days |
| Synchronization/PWA | 1–2 days |
| Testing | 2 days |
| Deployment | 1 day |

Estimated MVP effort: approximately 12–16 development days.

This is an estimate, not a fixed deadline.

## 11. Repository Structure

```text
homehub/
    frontend/
        src/
            components/
            pages/
            services/
            hooks/
            types/
    backend/
        app/
            api/
            models/
            schemas/
            services/
            core/
        tests/
    deployment/
        docker-compose.yml
        Dockerfile.frontend
        Dockerfile.backend
    docs/
        PRD.md
        IMPLEMENTATION_PLAN.md
    README.md
```

## 12. Development Workflow

1. Implement one feature at a time.
2. Write tests for business logic.
3. Run backend and frontend locally.
4. Validate UI on mobile browser.
5. Commit working code.
6. Deploy to homelab after a milestone passes testing.

Local AI coding workflow:
- Use Qwen for implementation assistance.
- Keep PRD and implementation plan in the repository.
- Give the AI one focused task at a time.
- Review generated code.
- Run tests before accepting changes.

## 13. Deployment Requirements

- Application shall run using Docker Compose.
- Database shall use persistent storage.
- Application shall restart automatically after server reboot.
- Application shall not expose ports publicly.
- Authentication shall be enabled.
- Database backup shall be included in the existing homelab backup strategy.
- Database restoration shall be tested before production use.

## 14. Definition of Done

A feature is complete when:
- Functional requirements are implemented.
- Relevant tests pass.
- Error handling is implemented.
- UI is responsive.
- API behavior is documented.
- Code is committed.
- Feature works in the deployed environment.

## 15. Future Roadmap

After MVP:
- Grocery list.
- Calendar.
- Reminders.
- Home maintenance tracker.
- Local AI assistant.
- Voice-assisted task entry.
- Optional remote access.
- Advanced tablet kiosk mode.
