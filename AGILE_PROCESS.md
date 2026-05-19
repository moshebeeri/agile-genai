# Agile GenAI Task Management Process

## Overview

This document describes the CSV-based agile task management system. All project information is stored in CSV files for easy editing, version control, and agile methodology compliance.

## CSV Files Structure

### 1. **backlog.csv** - Product Backlog
**Location**: `backlog.csv`

**Purpose**: Complete list of all planned work across all phases

**Columns**:
- `id` - Unique task identifier
- `category` - Work type (Backend, Frontend, Docs, etc.)
- `title` - Short task name
- `description` - Detailed description of what needs to be done
- `priority` - critical, high, medium, low
- `phase` - Which phase task belongs to
- `status` - pending, in_progress, completed, blocked
- `estimate_hours` - Estimated effort in hours
- `owner` - Team member responsible

**Usage**:
- Add all future work here
- Use for long-term planning
- Reference when planning sprints

### 2. **current_sprint.csv** - Active Sprint Tasks
**Location**: `current_sprint.csv`

**Purpose**: Tasks for the current active sprint

**Columns**:
- `id` - Unique task identifier
- `title` - Task name
- `category` - Work type
- `status` - pending, in_progress, completed, blocked
- `priority` - critical, high, medium, low
- `owner` - Responsible person
- `due_date` - Sprint deadline (YYYY-MM-DD)
- `estimate_hours` - Estimated hours
- `progress_percent` - 0-100% completion
- `dependencies` - Comma-separated list of tasks that must be done first
- `notes` - Additional context or blockers

**Usage**:
- Contains only tasks for current sprint
- Updated daily during standup
- Progress_percent increases as work completes
- Drag items back to backlog.csv if deprioritized
- Drag items to completed_tasks.csv when done

### 3. **completed_tasks.csv** - Historical Record
**Location**: `completed_tasks.csv`

**Purpose**: Archive of finished work for historical tracking

**Columns**:
- `id` - Task identifier
- `title` - Task name
- `category` - Work type
- `phase` - Which phase it was part of
- `completed_date` - Date finished (YYYY-MM-DD)
- `actual_hours` - Time actually spent
- `owner` - Person who completed it
- `notes` - Summary of what was done

**Usage**:
- Append completed tasks here
- Never delete from this file (historical record)
- Reference for velocity tracking
- Use for retrospectives

---

## Agile Workflow

### Daily Standup
1. Check `current_sprint.csv` status
2. Update `progress_percent` for in_progress tasks
3. Note blockers in `notes` column
4. Mark completed tasks → move to `completed_tasks.csv`

### During Sprint
- **Task Status Transitions**:
  1. Start: `status` = "pending" → "in_progress"
  2. Working: Update `progress_percent` (0% → 100%)
  3. Complete: Move row to `completed_tasks.csv`, update `completed_date` and `actual_hours`

- **Blockers**:
  - Set `status` = "blocked"
  - Add blocker details in `notes`
  - Reference dependencies that are blocking

- **Priority Changes**:
  - Can edit `priority` in current sprint
  - If task becomes non-critical, move to backlog.csv

### Sprint Planning
1. Look at `backlog.csv` by phase
2. Select items for next sprint
3. Create new `current_sprint.csv` with selected items
4. Set realistic due dates
5. Assign estimates in hours

### Sprint Review
1. Check completed items from `completed_tasks.csv`
2. Sum actual_hours vs estimate_hours for velocity
3. Calculate sprint velocity
4. Plan next sprint capacity based on velocity

---

## Key Principles

1. **Single Source of Truth**: All task tracking in CSV files
2. **Version Control**: CSV files committed to git with each update
3. **Agile Compliance**: Sprints, backlog, velocity tracking
4. **Simplicity**: CSV format is simple, readable, editable
5. **Auditability**: Complete history in completed_tasks.csv
6. **Scalability**: Easy to add/remove columns or phases

---

## Tools & Usage

### Viewing Progress
```bash
# View current sprint status
cat current_sprint.csv | column -t -s','

# Check completed work
tail -20 completed_tasks.csv

# See full backlog
cat backlog.csv | column -t -s','
```

### Updating Sprint Progress
Edit `current_sprint.csv`:
- Change `status` from "pending" to "in_progress"
- Update `progress_percent` as work advances
- Add notes about blockers or learnings

### Completing a Task
1. Set `progress_percent` = 100 in current_sprint.csv
2. Add row to completed_tasks.csv with actual_hours
3. Remove from current_sprint.csv
4. Commit with message: "Complete TASK-ID: Task name"

---
