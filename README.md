<p align="center">
  <h1 align="center">Agile GenAI</h1>
  <p align="center">
    <strong>CSV-based agile task management for AI-assisted development workflows</strong>
  </p>
  <p align="center">
    <a href="#features">Features</a> •
    <a href="#quick-start">Quick Start</a> •
    <a href="#ai-agents">AI Agents</a> •
    <a href="#configuration">Configuration</a> •
    <a href="#contributing">Contributing</a>
  </p>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
  <img src="https://img.shields.io/badge/dependencies-zero-success" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/build-single%20file-orange" alt="Single File">
</p>

---

## What is Agile GenAI?

A **single-file HTML dashboard** that transforms CSV task data into an interactive Kanban board. Designed for developers working with AI coding assistants who want lightweight, version-controlled task management.

**Perfect for:**
- Solo developers managing personal projects
- AI-assisted "vibe coding" workflows (Claude, Copilot, Cursor)
- Teams who want Git-trackable task management
- Anyone who prefers simplicity over complex tools

## Features

- **Zero Dependencies** - Single HTML file, no npm, no build tools
- **Git-Friendly** - CSV files track changes beautifully in version control
- **AI-Native** - Designed for AI agents to read/update tasks directly. Tasks carry an `agent_instructions` field with per-task AI guidance.
- **Offline-First** - Works locally as a `file://` page, no server required.
- **Optional local server** (`server.py`) - Python stdlib only. Adds REST endpoints, live CSV reload, and a "Save to Disk" button.
- **Customizable** - Configure via `config.json` (WIP limits, poll interval, theme, roles).
- **Light/Dark Themes** - Toggle between themes, persisted in localStorage
- **Demo Mode** - Preview with sample data using `?demo=true`
- **WIP Limits** - Configure per-status caps to enforce flow.
- **Time Tracking** - `started_at` / `completed_at` are stamped automatically on status transitions; `actual_hours` is computed and surfaced on the card.
- **Needs-Review column** - Park tasks that are waiting on a human without blocking your queue.
- **Markdown remarks** - Use `**bold**`, `*italic*`, `` `code` ``, ` ```fenced``` ` blocks, and links inside task remarks.
- **Sprint export** - One-click Markdown or CSV export of the active sprint.
- **Pre-commit hook** - Reminds you when code is staged without a task update.
- **Epic breakdown script** - `scripts/breakdown_epic.py` splits an epic into sub-tasks (deterministic or Claude-backed).

## Quick Start

### Option 1: Setup Script (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/agile-genai.git
cd agile-genai

# Run setup for your project
./setup.sh "My Project Name"

# Open the dashboard
open agile/index.html
```

The setup script creates an `agile/` folder with:
- Dashboard (`index.html`)
- Configuration (`config.json`)
- Empty CSV files ready for your tasks

### Option 2: Manual Setup

1. Copy `index.html` to your project
2. Copy `config.json`, `sprints.json`
3. Create empty CSV files with headers
4. Open `index.html` in browser

### Option 3: Demo Mode

Try it instantly without setup:
```
index.html?demo=true
```

### Option 4: Local Server (live reload + REST API)

For the full experience — live CSV reload, "Save to Disk" button, and a REST
API for external tools or agents — run the bundled Python server:

```bash
python3 server.py           # http://127.0.0.1:8765
python3 server.py --port 9000 --dir agile/
```

Endpoints (all under `/api`):

| Method | Path                  | Description                              |
|--------|-----------------------|------------------------------------------|
| GET    | `/api/tasks`          | Current sprint as JSON                   |
| POST   | `/api/tasks`          | Append a new sprint row                  |
| PUT    | `/api/tasks/<id>`     | Patch fields on a task                   |
| DELETE | `/api/tasks/<id>`     | Remove a task                            |
| POST   | `/api/tasks/bulk`     | Replace the entire CSV (dashboard uses this) |
| GET    | `/api/backlog`        | Backlog as JSON                          |
| POST   | `/api/backlog`        | Append a new backlog row                 |

## AI Agents

**This is the key feature!** Agile GenAI is designed for AI coding assistants to manage their own tasks.

### For AI Agents: Read [CLAUDE.md](CLAUDE.md)

The `CLAUDE.md` file contains detailed instructions for AI agents on how to:
- Read tasks from CSV files
- Update task status and progress
- Handle the complete workflow

### Quick Reference for Agents

```
BEFORE starting any task:
1. Read agile/current_sprint.csv
2. Find next pending task (check dependencies)
3. Update status to "in_progress"

AFTER completing a task:
1. Update status to "completed"
2. Set progress_percent to 100
3. Add notes about what was done
```

### Add to Your Project's CLAUDE.md

```markdown
## Task Management

This project uses Agile GenAI. Before and after each task:
- Read `agile/current_sprint.csv` for current tasks
- Update task status: pending → in_progress → completed
- Update progress_percent as you work (0, 25, 50, 75, 100)
- Add notes describing what was done
```

## Project Structure

```
your-project/
├── agile/                   # Created by setup.sh
│   ├── index.html          # Dashboard
│   ├── config.json         # Project configuration
│   ├── sprints.json        # Sprint definitions
│   ├── backlog.csv         # All tasks
│   ├── current_sprint.csv  # Active sprint
│   └── completed_tasks.csv # Archive
├── src/                    # Your code
└── CLAUDE.md               # AI agent instructions
```

## Configuration

Edit `agile/config.json` to customize:

```json
{
  "project": {
    "name": "My Project",
    "title": "My Project Sprint Dashboard"
  },
  "team": {
    "roles": ["Developer", "Designer", "AI Agent"],
    "categories": ["Backend", "Frontend", "Testing"],
    "priorities": ["critical", "high", "medium", "low"]
  }
}
```

## CSV Format

### current_sprint.csv
```csv
id,title,category,status,priority,owner,due_date,estimate_hours,progress_percent,dependencies,notes,agent_instructions,started_at,completed_at,actual_hours
TASK-001,Setup Database,Backend,in_progress,high,AI Agent,2025-01-07,4,50,"",Working on schema,"Use prisma; add seed data",2026-05-17T10:12:00Z,,
```

| Column | When to set | Notes |
|--------|-------------|-------|
| `agent_instructions` | When creating a task | Per-task AI guidance (free text). Surfaced in the modal and as a 🤖 badge on the card. |
| `started_at` | Auto on first move into `in_progress` | ISO 8601 timestamp. |
| `completed_at` | Auto on move into `completed` | Cleared if the task is reopened. |
| `actual_hours` | Auto on completion | Computed from `started_at` → `completed_at`. Displayed red on the card when over estimate. |

### Status Values
| Status | Description |
|--------|-------------|
| `pending` | Not started |
| `in_progress` | Currently being worked on |
| `needs_review` | Waiting on a human (review, approval, info). Agents should pick the next pending task instead of idling. |
| `completed` | Done |
| `blocked` | Cannot proceed (add reason in notes) |

## Dashboard Features

| Feature | Description |
|---------|-------------|
| **Kanban Board** | Drag-drop tasks between Pending / In Progress / Needs Review / Completed / Blocked |
| **Task Details** | Click to edit progress, notes, dependencies, agent instructions |
| **Backlog View** | Toggle sidebar, add new tasks |
| **Sprint Management** | Create unlimited sprints |
| **Export CSV** | Download updated data |
| **Export Markdown** | Sprint summary as a readable Markdown report |
| **Save to Disk** | Persists changes back to CSV via the local server (auto-detected) |
| **Live Reload** | Polls CSV mtime; refetches when an external edit lands and you have no unsaved work |
| **WIP Limits** | Per-column caps in `config.json`; column header glows when at/over limit |
| **Markdown Remarks** | Bold/italic/code/fenced-code/link support in remark text |
| **Theme Toggle** | Dark/light mode |

### WIP limit configuration

```jsonc
// config.json
"ui": {
  "wipLimits": { "in_progress": 3, "needs_review": 5 },
  "livePollSeconds": 5,
  "serverApi": "auto"   // "auto" | "off"
}
```

## Tooling

| Tool | Purpose | How to run |
|------|---------|------------|
| `server.py` | Local HTTP + REST server (Python stdlib only) | `python3 server.py` |
| `scripts/breakdown_epic.py` | Split a backlog epic into N sub-tasks (deterministic or Claude-backed) | `python3 scripts/breakdown_epic.py EPIC-001 --count 4` |
| `.githooks/pre-commit` | Warns if code is staged without a CSV update | Auto-installed by `dev-setup.sh`; or `git config core.hooksPath .githooks` |

### Architecture

```mermaid
flowchart LR
    subgraph Local
        CSV[(current_sprint.csv\nbacklog.csv)]
        Dashboard[index.html<br/>dashboard]
        Server[server.py<br/>REST + static]
        Hook[.githooks/pre-commit]
        Breakdown[scripts/breakdown_epic.py]
    end
    Agent[AI Agent<br/>Claude / Cursor / Copilot]

    Dashboard -- fetch --> Server
    Server <-- read/write --> CSV
    Breakdown -- writes --> CSV
    Hook -- inspects --> CSV
    Agent -- reads/writes --> CSV
    Agent -- HTTP --> Server
```

## Browser Support

| Browser | Version |
|---------|---------|
| Chrome/Edge | 90+ |
| Firefox | 88+ |
| Safari | 14+ |
| Mobile | Supported |

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Made for developers who code with AI assistants</strong>
</p>
