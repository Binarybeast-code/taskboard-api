# TaskBoard API

<One sentence: what it is and what makes it interesting. For example:
"A task-management REST API with JWT authentication and an AI assistant that
manages your tasks through tool use, with per-user rate limits and spend caps.">

## Features
- Register / login with hashed passwords (Argon2) and JWT tokens
- Task CRUD with per-user ownership (users can only see their own tasks)
- AI agent (Claude) that creates, lists and completes tasks via tool use
- Conversation history stored in PostgreSQL
- Per-user rate limit and daily token cap on the agent
- Alembic migrations, Docker Compose, automated tests

## Tech stack
FastAPI, Pydantic v2, SQLAlchemy 2.0, PostgreSQL 17, Alembic, pytest,
Docker Compose, Anthropic API, GitHub Actions

## Architecture
```mermaid
flowchart LR
    C[Client / Postman] -->|JWT| R[Routers: auth, tasks, agent]
    R --> S[Services]
    S --> DB[(PostgreSQL)]
    R --> A[Agent loop]
    A -->|messages + tools| M[Claude API]
    A -->|tool calls| S
```
<2-3 sentences explaining the diagram in your own words.>

## Quick start
1. `git clone <your repo url>` and `cd taskboard-api`
2. Copy `.env.example` to `.env` and fill in the values (never commit `.env`)
3. `docker compose up -d --build`
4. `docker compose exec api alembic upgrade head`
5. Open http://localhost:8000/docs

## Running the tests
`pytest`  (the tests never call the paid API)

## API overview
| Method | Path | Purpose |
|---|---|---|
| POST | /auth/register | Create an account |
| POST | /auth/login | Get a JWT (form data) |
| GET/POST | /tasks | List / create tasks |
| GET/PUT/DELETE | /tasks/{id} | Read / update / delete one task |
| POST | /agent/chat | Talk to the AI agent |

## Security decisions
- <Passwords hashed with Argon2, never stored or logged in plain text>
- <Other users' tasks return 404, not 403 (don't reveal what exists)>
- <The agent's user identity comes from the JWT, never from the model>
- <The agent has no delete tool (least privilege)>
- <Task text is treated as data, not instructions (prompt injection)>
- <Rate limit + daily token cap per user, so one user can't drain the API budget>

## 12-Factor notes
<A short table: which factor, where it appears in this project.>

## What I learned
<5 bullets in your own words. Include a bug you found and how you found it.>

## Known limitations / next steps
- Stored history keeps text only, not tool calls
- Counters are a soft cap (concurrent requests can overshoot slightly)
- No Redis; rate limiting uses PostgreSQL
- Not deployed yet

## Build log

I built this project in phases, each on its own branch and tagged in git
(see `git tag`).

### Phase 1: CRUD in memory
- POST /tasks creates a task (201)
- GET /tasks lists tasks, GET /tasks/{id} gets one (404 if missing)
- PUT /tasks/{id} updates, DELETE /tasks/{id} removes (204)

What I learned:
- Input model (TaskCreate) vs output model (Task)
- raise HTTPException for errors, return for success
- PUT is idempotent, POST is not

### Phase 2: <database with SQLAlchemy>
<2-3 bullets in your words: what changed, what you learned>

### Phase 3: <routers and project structure, 12-Factor config>
### Phase 4: <users, Argon2 password hashing, JWT, ownership>
### Phase 5: <automated tests, fixtures, test database>
### Phase 6: <Docker, PostgreSQL, Alembic migrations>
### Phase 7: <AI agent with tool use, conversation history>
### Phase 8: <GitHub Actions CI, rate limit and daily token cap>