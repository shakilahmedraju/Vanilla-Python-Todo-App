# To-Do List App

A small browser-based To-Do List app with a Python backend and vanilla JavaScript frontend.

## How to Run

1. Make sure you have Python 3 installed.
2. Open a terminal in this directory.
3. Run:
   ```
   python server.py
   ```
4. Open http://localhost:8000 in your browser.

## Assumptions

- UUIDs are used for task IDs to avoid collisions.
- The PATCH endpoint toggles the `done` status by default.
- If `tasks.json` is corrupted, the server starts with an empty list instead of crashing.

## What I'd Add With More Time

- Delete confirmation dialog before removing a task.
- Editing task titles inline.
- Drag-and-drop reordering of tasks.
- Due dates and priority levels.
- Filtering/searching tasks.
- Unit tests.
- HTTPS support.
