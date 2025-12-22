def display_tasks(task_list, title="TASKS"):
    if len(task_list) == 0:
        print(f"\nNo {title.lower()} found.\n")
        return
    
    print(f"\n{'='*80}")
    print(f"  {title} ({len(task_list)})")
    print(f"{'='*80}")
    
    header = "ID".ljust(10) + "Title".ljust(30) + "Status".ljust(15) + "Priority".ljust(10) + "Due Date".ljust(12)
    print(header)
    print("-"*80)
    
    for task in task_list:
        task_id = str(task.get('id', 'N/A'))[:8]
        task_title = task.get('title', 'Untitled')[:28]
        status = task.get('status', 'pending')
        priority = task.get('priority', 'Medium')
        due_date = task.get('due_date', 'N/A')
        
        status_icons = {
            'pending': '[Pending]',
            'in_progress': '[In Progress]',
            'completed': '[Completed]',
            'archived': '[Archived]'
        }
        status_display = status_icons.get(status, '[Unknown]')
        
        row = task_id.ljust(10) + task_title.ljust(30) + status_display.ljust(15) + priority.ljust(10) + due_date.ljust(12)
        print(row)
    
    print("="*80 + "\n")


def display_categories(categories_list):
    if len(categories_list) == 0:
        print("\nNo categories found.\n")
        return
    
    print("\n" + "="*60)
    print("  CATEGORIES")
    print("="*60)
    
    for cat in categories_list:
        name = cat.get('name', 'N/A')
        description = cat.get('description', '')[:30]
        print(f"  {name.ljust(20)}{description}")
    
    print("="*60 + "\n")


def display_summary(summary_dict):
    print("\n" + "="*60)
    print("  CATEGORY SUMMARY")
    print("="*60)
    
    for category, data in summary_dict.items():
        print(f"\n{category}:")
        print(f"  Total: {data.get('total', 0)}")
        print(f"  Pending: {data.get('pending', 0)}")
        print(f"  In Progress: {data.get('in_progress', 0)}")
        print(f"  Completed: {data.get('completed', 0)}")
    
    print("="*60 + "\n")


def display_stats(stats_dict):
    print("\n" + "="*60)
    print("  PRODUCTIVITY STATISTICS")
    print("="*60)
    print(f"Total Tasks: {stats_dict.get('total_tasks', 0)}")
    print(f"Completed: {stats_dict.get('completed_tasks', 0)}")
    print(f"Pending: {stats_dict.get('pending_tasks', 0)}")
    print(f"In Progress: {stats_dict.get('in_progress_tasks', 0)}")
    
    completion_rate = stats_dict.get('completion_rate', 0.0)
    print(f"\nCompletion Rate: {completion_rate:.1%}")
    
    print(f"\nThis Week: {stats_dict.get('tasks_completed_this_week', 0)} tasks completed")
    print(f"Last Week: {stats_dict.get('tasks_completed_last_week', 0)} tasks completed")
    
    avg_time = stats_dict.get('average_completion_time_days', 0)
    print(f"\nAverage Completion Time: {avg_time:.1f} days")
    
    category_trends = stats_dict.get('category_trends', {})
    if len(category_trends) > 0:
        print("\nCategory Trends:")
        for cat, count in category_trends.items():
            print(f"  {cat}: {count} completed")
    
    print("="*60 + "\n")

