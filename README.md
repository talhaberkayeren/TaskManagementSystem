# Task Management System

A terminal-based productivity tool for organizing personal tasks, categories, and schedules. This system provides a scriptable task tracker that works offline and synchronizes via plain text files.

## Features

- ✅ **Task CRUD Operations**: Create, read, update, and delete tasks
- 🔍 **Filtering & Search**: Filter by status, category, due date, or search by keywords
- 📁 **Category Management**: Organize tasks with categories and tags
- 📊 **Activity Logging**: Track all task changes with timestamps
- 📈 **Productivity Analytics**: View statistics and completion rates
- 💾 **Data Persistence**: Automatic saving with backup support
- 📅 **Due Date Tracking**: View overdue tasks and upcoming deadlines

## Project Structure

```
CSE101_Project/
├── main.py              # CLI interface and command routing
├── tasks.py             # Task CRUD, status updates, and filtering
├── categories.py        # Category/tag management
├── activity.py          # Activity log tracking and analytics
├── storage.py           # Data loading, saving, backups
├── test_task_manager.py # Automated tests
├── README.md            # This file
├── data/                # Runtime data files
│   ├── tasks.json       # Task data
│   ├── categories.json  # Category data
│   └── activity.log     # Activity log
├── backups/             # Backup files
└── reports/             # Exported reports
```

## Setup

### Prerequisites

- Python 3.7 or higher
- No external dependencies required (uses only standard library)

### Installation

1. Clone or download this project
2. Navigate to the project directory:
   ```bash
   cd CSE101_Project
   ```

3. The required directories (`data/`, `backups/`, `reports/`) are created automatically on first run

### Running the Application

```bash
python main.py
```

## Usage

### Main Menu

When you start the application, you'll see a daily summary of overdue tasks and tasks due today, followed by the main menu:

```
============================================================
  TASK MANAGEMENT SYSTEM
============================================================
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Mark Task Status
6. Manage Categories
7. View Analytics
8. Backup Data
9. Exit
============================================================
```

### Example Workflows

#### Daily Workflow: Add → Filter → Complete

1. **Add a new task:**
   - Select option `1` from the main menu
   - Enter task title (required)
   - Optionally add description, category, priority, and due date
   - Task is automatically saved

2. **View pending tasks:**
   - Select option `2` (View Tasks)
   - Choose option `2` (Pending tasks)
   - View your list of pending tasks

3. **Mark task as completed:**
   - Select option `5` (Mark Task Status)
   - Enter the task ID
   - Select `3` (completed)
   - Task status is updated and completion timestamp is recorded

#### Organizing Tasks with Categories

1. **Create a category:**
   - Select option `6` (Manage Categories)
   - Choose option `2` (Add category)
   - Enter category name, description, and optional color

2. **Assign tasks to categories:**
   - When creating or updating a task, specify the category name
   - Tasks can be filtered by category in the View Tasks menu

3. **View tasks by category:**
   - Select option `2` (View Tasks)
   - Choose option `7` (Filter by category)
   - Select the desired category

#### Searching and Filtering

1. **Search tasks:**
   - Select option `2` (View Tasks)
   - Choose option `8` (Search tasks)
   - Enter keywords to search in task titles and descriptions

2. **Filter by due date:**
   - Select option `2` (View Tasks)
   - Choose option `6` (Upcoming tasks) to see tasks due in the next 7 days
   - Or choose option `5` (Overdue tasks) to see past-due items

#### Viewing Analytics

1. **View productivity statistics:**
   - Select option `7` (View Analytics)
   - View completion rates, weekly stats, and category trends
   - Optionally export the report to a JSON file

#### Backup and Recovery

1. **Create a backup:**
   - Select option `8` (Backup Data)
   - Backup files are saved to the `backups/` directory with timestamps

2. **Automatic recovery:**
   - If data files become corrupted, the system attempts to restore from the latest backup
   - Backups are created automatically before major operations

## Task Fields

Each task includes the following fields:

- **id**: Unique identifier (auto-generated)
- **title**: Task title (required)
- **description**: Detailed description (optional)
- **category**: Category name (optional)
- **priority**: Low, Medium, or High (default: Medium)
- **status**: pending, in_progress, completed, or archived (default: pending)
- **due_date**: Due date in YYYY-MM-DD format (optional)
- **created_at**: Creation timestamp (auto-generated)
- **updated_at**: Last update timestamp (auto-updated)
- **completed_at**: Completion timestamp (set when status changes to completed)
- **subtasks**: List of subtasks (optional)

## Category Fields

Each category includes:

- **id**: Unique identifier (auto-generated)
- **name**: Category name (required, must be unique)
- **description**: Category description (optional)
- **color**: Color code for display (optional)
- **default_priority**: Default priority for tasks in this category (optional)

## Data Files

### tasks.json
Stores all task data in JSON format. Example:
```json
[
  {
    "id": "abc12345",
    "title": "Complete project",
    "description": "Finish the task manager",
    "category": "Work",
    "priority": "High",
    "status": "in_progress",
    "due_date": "2024-12-31",
    "created_at": "2024-01-01",
    "updated_at": "2024-01-15",
    "completed_at": null,
    "subtasks": []
  }
]
```

### categories.json
Stores category definitions in JSON format.

### activity.log
Stores activity log entries in JSON Lines format (one JSON object per line).

## Testing

Run the automated test suite:

```bash
python test_task_manager.py
```

The tests cover:
- Task creation, update, and deletion
- Task filtering by status and category
- Task search functionality
- Data persistence and loading
- Backup and restoration
- Category management
- Activity logging
- Productivity statistics

**Note**: Tests use temporary directories and do not modify production data files.

## Validation & Business Rules

- **Due dates**: Must be in YYYY-MM-DD format
- **Priority**: Must be Low, Medium, or High
- **Status**: Must be pending, in_progress, completed, or archived
- **Category names**: Must be unique
- **Task IDs**: Auto-generated, unique identifiers
- **Overdue detection**: Tasks with past due dates and non-completed status are marked as overdue

## Error Handling

The system handles errors gracefully:
- Invalid date formats show helpful error messages
- Missing required fields are validated before saving
- Corrupted data files attempt automatic restoration from backups
- Category deletion is prevented if tasks still reference the category

## Keyboard Shortcuts

- `Ctrl+C`: Interrupt and save data before exiting

## Tips

1. **Daily Summary**: Check the daily summary at startup to see overdue and due-today tasks
2. **Regular Backups**: Use the backup feature regularly, especially before major changes
3. **Categories**: Create categories early to organize tasks from the start
4. **Due Dates**: Set due dates to enable overdue detection and upcoming task views
5. **Search**: Use search to quickly find tasks when you have many items

## Troubleshooting

### Data file corruption
If you see errors about corrupted data files:
1. Check the `backups/` directory for recent backups
2. Manually restore from a backup if needed
3. The system attempts automatic restoration on load

### Category deletion errors
If you can't delete a category:
- Reassign tasks to other categories first
- Or delete/update tasks that use the category

### Date format errors
Always use YYYY-MM-DD format for dates (e.g., 2024-12-31)

## Future Enhancements (Optional)

- Calendar view with tasks grouped by due date
- Subtask management interface
- Tag system (multiple tags per task)
- Reminder notifications
- Data export to CSV
- Command-line arguments for batch operations

## License

This project is part of a CSE101 course assignment.

## Author

Created as part of Python Term Project - To-Do & Task Management System

