import sys
import os
import time

import activity
import categories
import storage
import tasks
import views


def validate_date_format(date_str):
    if not date_str:
        return True
    
    parts = date_str.split('-')
    if len(parts) != 3:
        return False
    
    if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
        return False
    
    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    
    if year < 2000 or year > 2100:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1 or day > 31:
        return False
    
    return True


class TaskManagerCLI:
    def __init__(self):
        self.base_dir = "data"
        self.backup_dir = "backups"
        self.tasks_list = []
        self.categories_list = []
        self.activity_log = []
        self.load_data()
        self.show_daily_summary()
    
    def load_data(self):
        self.tasks_list, self.categories_list, self.activity_log = storage.load_state(self.base_dir)
    
    def save_data(self):
        storage.save_state(self.base_dir, self.tasks_list, self.categories_list, [])
    
    def log_event(self, action, task_id="", summary=""):
        event = {
            'timestamp': activity.get_current_timestamp(),
            'action': action,
            'task_id': task_id,
            'summary': summary
        }
        activity.log_activity(os.path.join(self.base_dir, "activity.log"), event)
        self.activity_log.append(event)
    
    def show_daily_summary(self):
        today = tasks.get_current_date()
        overdue = tasks.get_overdue_tasks(self.tasks_list)
        due_today_list = []
        for t in self.tasks_list:
            if t.get('due_date') == today:
                due_today_list.append(t)
        
        if len(overdue) > 0 or len(due_today_list) > 0:
            print("\n" + "="*60)
            print("  DAILY SUMMARY")
            print("="*60)
            if len(overdue) > 0:
                print(f"\nOVERDUE TASKS ({len(overdue)}):")
                for i in range(min(5, len(overdue))):
                    task = overdue[i]
                    print(f"   - {task.get('title', 'Untitled')} (Due: {task.get('due_date', 'N/A')})")
                if len(overdue) > 5:
                    print(f"   ... and {len(overdue) - 5} more")
            
            if len(due_today_list) > 0:
                print(f"\nDUE TODAY ({len(due_today_list)}):")
                for i in range(min(5, len(due_today_list))):
                    task = due_today_list[i]
                    print(f"   - {task.get('title', 'Untitled')}")
                if len(due_today_list) > 5:
                    print(f"   ... and {len(due_today_list) - 5} more")
            print("="*60 + "\n")
    
    def add_task(self):
        print("\n--- Add New Task ---")
        title = input("Title: ").strip()
        if not title:
            print("Error: Title is required!")
            return
        
        description = input("Description (optional): ").strip()
        
        if len(self.categories_list) > 0:
            print("\nAvailable categories:")
            for i in range(len(self.categories_list)):
                cat = self.categories_list[i]
                print(f"  {i+1}. {cat.get('name', 'N/A')}")
            cat_choice = input("\nCategory (number or name, optional): ").strip()
            category = ""
            if cat_choice:
                if cat_choice.isdigit():
                    idx = int(cat_choice) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        category = self.categories_list[idx].get('name', '')
                else:
                    category = cat_choice
        else:
            category = input("Category (optional): ").strip()
        
        priority = input("Priority (Low/Medium/High, default: Medium): ").strip()
        priority_lower = priority.lower()
        if priority_lower == 'low':
            priority = 'Low'
        elif priority_lower == 'medium':
            priority = 'Medium'
        elif priority_lower == 'high':
            priority = 'High'
        else:
            priority = 'Medium'
        
        due_date = input("Due date (YYYY-MM-DD, optional): ").strip()
        if due_date:
            if not validate_date_format(due_date):
                print("Error: Invalid date format! Use YYYY-MM-DD")
                return
        
        task_data = {
            'title': title,
            'description': description,
            'category': category,
            'priority': priority,
            'due_date': due_date
        }
        
        new_task = tasks.create_task(self.tasks_list, task_data)
        self.log_event('task_created', new_task['id'], f"Created task: {title}")
        self.save_data()
        print(f"\nSuccess! Task created with ID: {new_task['id']}\n")
    
    def view_tasks(self):
        print("\n--- View Tasks ---")
        print("1. All tasks")
        print("2. Pending tasks")
        print("3. In progress tasks")
        print("4. Completed tasks")
        print("5. Overdue tasks")
        print("6. Upcoming tasks (next 7 days)")
        print("7. Filter by category")
        print("8. Search tasks")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == '1':
            views.display_tasks(self.tasks_list, "ALL TASKS")
        elif choice == '2':
            filtered = tasks.filter_tasks(self.tasks_list, status='pending')
            views.display_tasks(filtered, "PENDING TASKS")
        elif choice == '3':
            filtered = tasks.filter_tasks(self.tasks_list, status='in_progress')
            views.display_tasks(filtered, "IN PROGRESS TASKS")
        elif choice == '4':
            filtered = tasks.filter_tasks(self.tasks_list, status='completed')
            views.display_tasks(filtered, "COMPLETED TASKS")
        elif choice == '5':
            overdue = tasks.get_overdue_tasks(self.tasks_list)
            views.display_tasks(overdue, "OVERDUE TASKS")
        elif choice == '6':
            upcoming = tasks.upcoming_tasks(self.tasks_list, 7)
            views.display_tasks(upcoming, "UPCOMING TASKS (NEXT 7 DAYS)")
        elif choice == '7':
            if len(self.categories_list) == 0:
                print("\nError: No categories available!")
                return
            print("\nAvailable categories:")
            for i in range(len(self.categories_list)):
                cat = self.categories_list[i]
                print(f"  {i+1}. {cat.get('name', 'N/A')}")
            cat_choice = input("\nSelect category (number or name): ").strip()
            category = ""
            if cat_choice.isdigit():
                idx = int(cat_choice) - 1
                if idx >= 0 and idx < len(self.categories_list):
                    category = self.categories_list[idx].get('name', '')
            else:
                category = cat_choice
            if category:
                filtered = tasks.filter_tasks(self.tasks_list, category=category)
                views.display_tasks(filtered, f"CATEGORY: {category}")
        elif choice == '8':
            query = input("Search query: ").strip()
            if query:
                results = tasks.search_tasks(self.tasks_list, query)
                views.display_tasks(results, f"SEARCH RESULTS: '{query}'")
    
    def update_task(self):
        task_id = input("\nEnter task ID: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Error: Task with ID {task_id} not found!")
            return
        
        print(f"\nUpdating task: {task.get('title')}")
        print("Leave fields blank to keep current values.\n")
        
        updates = {}
        
        title = input(f"Title [{task.get('title')}]: ").strip()
        if title:
            updates['title'] = title
        
        description = input(f"Description [{task.get('description', '')}]: ").strip()
        if description or task.get('description'):
            updates['description'] = description if description else task.get('description', '')
        
        category = input(f"Category [{task.get('category', '')}]: ").strip()
        if category or task.get('category'):
            updates['category'] = category if category else task.get('category', '')
        
        priority = input(f"Priority (Low/Medium/High) [{task.get('priority', 'Medium')}]: ").strip()
        if priority:
            priority_lower = priority.lower()
            if priority_lower == 'low':
                updates['priority'] = 'Low'
            elif priority_lower == 'medium':
                updates['priority'] = 'Medium'
            elif priority_lower == 'high':
                updates['priority'] = 'High'
        
        due_date = input(f"Due date (YYYY-MM-DD) [{task.get('due_date', '')}]: ").strip()
        if due_date:
            if validate_date_format(due_date):
                updates['due_date'] = due_date
            else:
                print("Error: Invalid date format! Update cancelled.")
                return
        
        if len(updates) > 0:
            tasks.update_task(self.tasks_list, task_id, updates)
            self.log_event('task_updated', task_id, f"Updated task: {task.get('title')}")
            self.save_data()
            print("\nSuccess! Task updated.\n")
        else:
            print("\nNo changes made.\n")
    
    def delete_task(self):
        task_id = input("\nEnter task ID to delete: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Error: Task with ID {task_id} not found!")
            return
        
        print(f"\nTask to delete: {task.get('title')}")
        confirm = input("Are you sure? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            tasks.delete_task(self.tasks_list, task_id)
            self.log_event('task_deleted', task_id, f"Deleted task: {task.get('title')}")
            self.save_data()
            print("\nSuccess! Task deleted.\n")
        else:
            print("\nDeletion cancelled.\n")
    
    def mark_status(self):
        task_id = input("\nEnter task ID: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Error: Task with ID {task_id} not found!")
            return
        
        print(f"\nCurrent status: {task.get('status')}")
        print("1. pending")
        print("2. in_progress")
        print("3. completed")
        print("4. archived")
        
        choice = input("\nSelect new status: ").strip()
        status_map = {'1': 'pending', '2': 'in_progress', '3': 'completed', '4': 'archived'}
        
        if choice in status_map:
            new_status = status_map[choice]
            tasks.mark_task_status(self.tasks_list, task_id, new_status)
            self.log_event('task_status_changed', task_id, f"Status changed to {new_status}")
            self.save_data()
            print(f"\nSuccess! Task status updated to {new_status}.\n")
        else:
            print("\nError: Invalid choice!\n")
    
    def manage_categories(self):
        while True:
            print("\n--- Category Management ---")
            print("1. List categories")
            print("2. Add category")
            print("3. Update category")
            print("4. Delete category")
            print("5. Back to main menu")
            
            choice = input("\nSelect option: ").strip()
            
            if choice == '1':
                if len(self.categories_list) == 0:
                    print("\nNo categories found.\n")
                else:
                    views.display_categories(self.categories_list)
            
            elif choice == '2':
                name = input("\nCategory name: ").strip()
                if not name:
                    print("Error: Name is required!")
                    continue
                description = input("Description (optional): ").strip()
                color = input("Color (optional): ").strip()
                if not color:
                    color = 'white'
                
                try:
                    new_cat = categories.add_category(self.categories_list, {
                        'name': name,
                        'description': description,
                        'color': color
                    })
                    self.save_data()
                    print(f"\nSuccess! Category '{name}' created.\n")
                except ValueError as e:
                    print(f"\nError: {e}\n")
            
            elif choice == '3':
                if len(self.categories_list) == 0:
                    print("\nError: No categories available!")
                    continue
                print("\nAvailable categories:")
                for i in range(len(self.categories_list)):
                    cat = self.categories_list[i]
                    print(f"  {i+1}. {cat.get('name', 'N/A')}")
                cat_id = input("\nEnter category ID or number: ").strip()
                if cat_id.isdigit():
                    idx = int(cat_id) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        cat_id = self.categories_list[idx].get('id')
                
                cat = categories.find_category_by_id(self.categories_list, cat_id)
                if not cat:
                    print("Error: Category not found!")
                    continue
                
                description = input(f"Description [{cat.get('description', '')}]: ").strip()
                updates = {}
                if description:
                    updates['description'] = description
                
                try:
                    categories.update_category(self.categories_list, cat_id, updates)
                    self.save_data()
                    print("\nSuccess! Category updated.\n")
                except ValueError as e:
                    print(f"\nError: {e}\n")
            
            elif choice == '4':
                if len(self.categories_list) == 0:
                    print("\nError: No categories available!")
                    continue
                print("\nAvailable categories:")
                for i in range(len(self.categories_list)):
                    cat = self.categories_list[i]
                    print(f"  {i+1}. {cat.get('name', 'N/A')}")
                cat_id = input("\nEnter category ID or number: ").strip()
                if cat_id.isdigit():
                    idx = int(cat_id) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        cat_id = self.categories_list[idx].get('id')
                
                try:
                    if categories.delete_category(self.categories_list, cat_id, self.tasks_list):
                        self.save_data()
                        print("\nSuccess! Category deleted.\n")
                except ValueError as e:
                    print(f"\nError: {e}\n")
            
            elif choice == '5':
                break
    
    def view_analytics(self):
        stats = activity.productivity_stats(self.tasks_list, self.activity_log)
        views.display_stats(stats)
        
        export = input("Export report? (yes/no): ").strip().lower()
        if export == 'yes':
            import time
            filename = f"productivity_report_{int(time.time())}.json"
            report_path = activity.export_report(stats, filename)
            print(f"\nSuccess! Report exported to: {report_path}\n")
    
    def backup_data(self):
        backup_files = storage.backup_state(self.base_dir, self.backup_dir)
        if len(backup_files) > 0:
            print(f"\nSuccess! {len(backup_files)} file(s) backed up.\n")
        else:
            print("\nError: No files to backup!\n")
    
    def run(self):
        while True:
            print("\n" + "="*60)
            print("  TASK MANAGEMENT SYSTEM")
            print("="*60)
            print("1. Add Task")
            print("2. View Tasks")
            print("3. Update Task")
            print("4. Delete Task")
            print("5. Mark Task Status")
            print("6. Manage Categories")
            print("7. View Analytics")
            print("8. Backup Data")
            print("9. Exit")
            print("="*60)
            
            choice = input("\nSelect option: ").strip()
            
            if choice == '1':
                self.add_task()
            elif choice == '2':
                self.view_tasks()
            elif choice == '3':
                self.update_task()
            elif choice == '4':
                self.delete_task()
            elif choice == '5':
                self.mark_status()
            elif choice == '6':
                self.manage_categories()
            elif choice == '7':
                self.view_analytics()
            elif choice == '8':
                self.backup_data()
            elif choice == '9':
                self.save_data()
                print("\nGoodbye! Data saved.\n")
                break
            else:
                print("\nError: Invalid option! Please try again.\n")


def main():
    try:
        cli = TaskManagerCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Saving data...")
        cli.save_data()
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
