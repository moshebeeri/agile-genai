# Agile GenAI Dashboard - Product Specification

**Version**: 1.0
**Status**: Design
**Type**: Interactive Web Application

---

## Executive Summary

Create an interactive web-based agile task management dashboard that visualizes CSV-based task data with Kanban board, drag-and-drop functionality, and real-time remarks/notes capability.

**Key Features**:
- Kanban board visualization (pending → in_progress → completed → blocked)
- Drag-and-drop task management
- Interactive task details and remarks
- CSV import/export
- Phase filtering
- Priority/category highlighting
- Real-time progress tracking
- Dependency visualization

---

## Product Vision

> A beautiful, interactive dashboard that transforms CSV agile data into a visual, collaborative workspace. Users can see their sprints at a glance, move tasks across statuses with drag-and-drop, add remarks for agents, and seamlessly export back to CSV.

---

## User Stories

### User Story 1: View Sprint Overview
```gherkin
Given a user opens the agile dashboard
When the current_sprint.csv is loaded
Then they see all 8 Phase 1A tasks in a Kanban board view
And tasks are organized in columns: pending, in_progress, completed, blocked
And each task shows: ID, title, priority, estimate hours, due date
```

### User Story 2: Drag and Drop Tasks
```gherkin
Given a user sees a task in the pending column
When they drag the task to the in_progress column
Then the task status is updated to "in_progress"
And progress_percent is set to default (25%)
And the CSV is marked for export
```

### User Story 3: Update Task Progress
```gherkin
Given a task is in the in_progress column
When the user clicks the task to view details
Then a modal opens showing full task information
And they can adjust progress_percent slider (0-100)
And they can add/edit remarks for the coding agent
And changes are reflected in real-time
```

### User Story 4: Add Agent Remarks
```gherkin
Given a task is selected
When the user adds a remark in the notes field
Then the remark is tagged with timestamp and user
And formatting supports markdown
And remarks are separate from task notes
```

### User Story 5: View Backlog
```gherkin
Given a user clicks "View Backlog"
When the backlog.csv is loaded
Then they see all 22+ tasks organized by phase
And they can filter by phase or priority
And they can drag tasks to current_sprint.csv
```

### User Story 6: Visualize Dependencies
```gherkin
Given a task has dependencies
When the task is displayed
Then dependency lines connect blocking tasks
And blocked tasks are highlighted in red
And clicking shows dependency chain
```

### User Story 7: Export Updates
```gherkin
Given a user has made changes (drag-drop, progress updates, remarks)
When they click "Export to CSV"
Then a download starts with updated CSVs
And current_sprint.csv includes all changes
And completed_tasks.csv is updated for finished tasks
```

### User Story 8: Phase Planning
```gherkin
Given a user clicks "Plan Next Sprint"
When they can drag items from backlog to current_sprint
And set due dates and priorities
Then they can generate a new current_sprint.csv
```

---

## Feature Requirements

### 1. Kanban Board View

**Display**:
- Four columns: pending, in_progress, completed, blocked
- Tasks displayed as cards in columns
- Each card shows:
  - Task ID (colored by priority)
  - Task title
  - Priority badge (🔴 critical, 🟠 high, 🟡 medium, 🟢 low)
  - Category tag (Backend, Frontend, Testing, etc.)
  - Estimate hours
  - Due date (red if overdue)
  - Progress bar (in_progress only, 0-100%)
  - Avatar/owner initials

**Interactions**:
- Hover shows full description tooltip
- Click opens task detail modal
- Drag-drop between columns
- Reorder within column (optional)

**Visual Design**:
- Clean, modern card design
- Color-coded by priority
- Smooth animations
- Responsive layout (desktop-first, mobile-friendly)

### 2. Task Detail Modal

**Displays**:
- Full task ID, title, category
- Description (markdown rendering)
- Priority and status
- Owner and due date
- Estimate hours vs actual hours
- Dependencies list (with links)
- Progress bar (drag slider 0-100%)
- Notes field (task notes read-only)
- Agent Remarks section (editable, with timestamps)

**Interactions**:
- Edit progress_percent slider
- Add/edit remarks
- View/edit dependencies
- Mark as blocked with reason
- Change status (with confirmation)
- Close modal

### 3. Backlog View

**Display**:
- All 22+ tasks in backlog.csv
- Organized by phase (1A, 2, 3, 4, 5, 6)
- Grouped by priority within phase
- Each task shows same info as Kanban card

**Interactions**:
- Filter by phase
- Filter by priority or category
- Search by task ID or title
- Drag items to current_sprint.csv
- Drag items to completed_tasks.csv
- Preview task details

### 4. Agent Remarks System

**Features**:
- Separate from task notes (non-destructive)
- Timestamp with each remark
- Markdown support
- Mentions (@moshe, @agent, etc.)
- Color-coded by author (user vs agent)
- Thread-like display
- Export capability

**Format in CSV**:
```
remarks = [
  {
    timestamp: "2025-12-09T10:30:00Z",
    author: "Moshe Beeri",
    text: "Started document generation service",
    type: "user"
  },
  {
    timestamp: "2025-12-09T11:00:00Z",
    author: "Claude Code Agent",
    text: "Implemented DocumentGenerationService - ready for review",
    type: "agent"
  }
]
```

### 5. Progress Tracking

**Features**:
- Visual progress bar for in_progress tasks
- Drag slider (0-100%)
- Estimated vs actual hours tracking
- Velocity calculation
- Sprint burndown (optional)
- Completion date estimate

**Display**:
- Progress bar with percentage
- Hours: estimated (4h) → actual (in progress)
- Days remaining until due
- Blocker status (if any)

### 6. Dependency Visualization

**Features**:
- Show blocking dependencies
- Draw lines between dependent tasks
- Highlight blocked tasks in red
- Show dependency chain on hover
- Prevent closing task until dependencies cleared

**Display**:
- In Kanban: small dependency indicator
- In modal: full dependency list with status
- Links to dependent tasks
- Visual tree of dependencies

### 7. Data Management

**CSV Import**:
- Load backlog.csv, current_sprint.csv, completed_tasks.csv
- Parse and validate data
- Show import status

**CSV Export**:
- Generate updated CSVs
- Include all changes (status, progress, remarks)
- Download as ZIP file
- Option to auto-save to local storage

**Local Storage**:
- Cache CSV data for offline viewing
- Save user preferences (view, filters)
- Cache remarks (sync on export)

### 8. Analytics & Reporting

**Display**:
- Sprint metrics: velocity, burndown
- Task count by status
- Average estimate vs actual
- Critical task count
- Completion rate
- Days remaining in sprint

**Charts**:
- Sprint burndown chart
- Task count by category
- Priority distribution
- Phase progress

---

## Design Requirements

### Visual Style
- **Color Scheme**:
  - Critical: 🔴 #FF4444 (red)
  - High: 🟠 #FFA500 (orange)
  - Medium: 🟡 #FFD700 (gold)
  - Low: 🟢 #44AA44 (green)
  - Pending: #CCCCCC (gray)
  - In Progress: #4488FF (blue)
  - Completed: #44DD44 (light green)
  - Blocked: #FF6666 (red)

- **Typography**:
  - Headlines: Open Sans Bold
  - Body: Open Sans Regular
  - Code: Courier New (for task IDs)
  - Sizes: 24px (H1), 18px (H2), 14px (body), 12px (labels)

- **Layout**:
  - Max width: 1600px (desktop)
  - Padding: 20px
  - Column gap: 20px
  - Card padding: 15px
  - Border radius: 8px

- **Interactions**:
  - Smooth transitions: 0.3s
  - Drag-drop feedback: 0.2s
  - Modal animations: fade in/out
  - Button hover effects

### Responsive Design
- Desktop: Full Kanban view, side panel
- Tablet: Kanban with collapsed side panel
- Mobile: Stacked view, swipe between columns

---

## Technical Requirements

### Technology Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no frameworks for simplicity)
- **Visualization**: Canvas API for dependency lines (not Three.js - simpler/faster)
- **Data**: In-memory CSV parsing, local storage for cache
- **Package**: Single HTML file with embedded CSS and JS (no build tool needed)

### File Structure
```
/product/management/
├── index.html          ← Main application (all-in-one)
├── backlog.csv         ← Data
├── current_sprint.csv  ← Data
├── completed_tasks.csv ← Data
└── AGILE_DASHBOARD_SPEC.md ← This file
```

### Browser Support
- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

### Performance Requirements
- Load time: < 1s
- Drag-drop: smooth (60fps)
- Modal open: < 200ms
- Export: < 500ms
- Handle 200+ tasks without lag

### Accessibility
- WCAG 2.1 AA compliant
- Keyboard navigation (Tab, Enter, Escape)
- Screen reader support (ARIA labels)
- Color not only indicator (use icons)
- Sufficient contrast ratios

---

## Success Criteria

✅ **MVP Success** (Week 1):
- [ ] Kanban board displays current_sprint.csv correctly
- [ ] Drag-drop works between columns
- [ ] Task modal shows full details
- [ ] Progress slider updates task
- [ ] Basic remarks adding works
- [ ] Export to CSV works
- [ ] Responsive on desktop and tablet

✅ **Enhanced** (Week 2):
- [ ] Backlog view with filtering
- [ ] Dependency visualization
- [ ] Agent remarks with timestamps
- [ ] Sprint analytics dashboard
- [ ] Local storage caching
- [ ] Mobile fully responsive

✅ **Production Ready** (Week 3):
- [ ] Full accessibility compliance
- [ ] Auto-save functionality
- [ ] Offline mode
- [ ] Search functionality
- [ ] Phase planning view
- [ ] Performance optimized

---

## Out of Scope (Phase 1)

- Real-time collaboration (multi-user)
- Database backend (CSV only)
- User authentication
- Three.js 3D visualization (keeping it 2D for simplicity)
- Mobile apps (web-only)
- Print styles (export to CSV instead)

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Page Load Time | < 1s |
| Drag-Drop Responsiveness | 60fps |
| Task Modal Open Time | < 200ms |
| Export Time | < 500ms |
| Mobile Responsive | 100% of screens |
| Accessibility Score | 95+ |
| User Satisfaction | 4.5/5 stars |

---

## Implementation Approach

### Phase 1: MVP (This Week)
1. Create single HTML file with:
   - Kanban board UI
   - CSV parsing logic
   - Drag-drop functionality
   - Task modal
   - Basic export

### Phase 2: Enhanced (Next Week)
2. Add:
   - Backlog view
   - Dependency visualization
   - Agent remarks system
   - Analytics dashboard
   - Local storage

### Phase 3: Production (Following Week)
3. Optimize:
   - Accessibility
   - Performance
   - Mobile UX
   - Auto-save

---

## References

- **Agile Process**: `/product/management/AGILE_PROCESS.md`
- **Backlog Data**: `/product/management/backlog.csv`
- **Current Sprint**: `/product/management/current_sprint.csv`
- **Completed Tasks**: `/product/management/completed_tasks.csv`

---

**Status**: Ready for Implementation
**Next Step**: Create index.html with MVP features

---

**Document History**:
- v1.0 - Initial specification (Dec 9, 2025)
