import json
import os
import shutil


def load_state(base_dir):
    tasks = []
    categories = []
    activity_log = []
    
    tasks_path = os.path.join(base_dir, "tasks.json")
    if os.path.exists(tasks_path):
        try:
            with open(tasks_path, 'r', encoding='utf-8') as f:
                tasks = json.load(f)
                if not validate_task_schema(tasks):
                    raise ValueError("Gecersiz gorev yapisi")
        except:
            backup_path = os.path.join("backups", "tasks.json")
            if os.path.exists(backup_path):
                shutil.copy(backup_path, tasks_path)
                with open(tasks_path, 'r', encoding='utf-8') as f:
                    tasks = json.load(f)
            else:
                tasks = []
    
    categories_path = os.path.join(base_dir, "categories.json")
    if os.path.exists(categories_path):
        try:
            with open(categories_path, 'r', encoding='utf-8') as f:
                categories = json.load(f)
        except:
            categories = []
    
    activity_path = os.path.join(base_dir, "activity.log")
    if os.path.exists(activity_path):
        try:
            with open(activity_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            activity_log.append(json.loads(line))
                        except:
                            continue
        except:
            activity_log = []
    
    return tasks, categories, activity_log


def save_state(base_dir, tasks, categories, activity_log):
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)
    
    tasks_path = os.path.join(base_dir, "tasks.json")
    with open(tasks_path, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)
    
    categories_path = os.path.join(base_dir, "categories.json")
    with open(categories_path, 'w', encoding='utf-8') as f:
        json.dump(categories, f, indent=2, ensure_ascii=False)
    
    activity_path = os.path.join(base_dir, "activity.log")
    with open(activity_path, 'a', encoding='utf-8') as f:
        for entry in activity_log:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')


def backup_state(base_dir, backup_dir):
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    backup_files = []
    
    tasks_path = os.path.join(base_dir, "tasks.json")
    if os.path.exists(tasks_path):
        import time
        timestamp = str(int(time.time()))
        backup_tasks = os.path.join(backup_dir, f"tasks_{timestamp}.json")
        shutil.copy(tasks_path, backup_tasks)
        backup_files.append(backup_tasks)
        
        latest_tasks = os.path.join(backup_dir, "tasks.json")
        shutil.copy(tasks_path, latest_tasks)
    
    categories_path = os.path.join(base_dir, "categories.json")
    if os.path.exists(categories_path):
        import time
        timestamp = str(int(time.time()))
        backup_categories = os.path.join(backup_dir, f"categories_{timestamp}.json")
        shutil.copy(categories_path, backup_categories)
        backup_files.append(backup_categories)
        
        latest_categories = os.path.join(backup_dir, "categories.json")
        shutil.copy(categories_path, latest_categories)
    
    activity_path = os.path.join(base_dir, "activity.log")
    if os.path.exists(activity_path):
        import time
        timestamp = str(int(time.time()))
        backup_activity = os.path.join(backup_dir, f"activity_{timestamp}.log")
        shutil.copy(activity_path, backup_activity)
        backup_files.append(backup_activity)
    
    return backup_files


def validate_task_schema(tasks):
    required_fields = ['id', 'title', 'status', 'created_at']
    
    for task in tasks:
        if not isinstance(task, dict):
            return False
        
        for field in required_fields:
            if field not in task:
                return False
        
        if not isinstance(task['id'], str):
            return False
        if not isinstance(task['title'], str):
            return False
        if task['status'] not in ['pending', 'in_progress', 'completed', 'archived']:
            return False
        
        date_fields = ['due_date', 'created_at', 'updated_at', 'completed_at']
        for field in date_fields:
            if field in task and task[field]:
                date_str = str(task[field])
                if len(date_str) == 10:
                    parts = date_str.split('-')
                    if len(parts) != 3:
                        return False
                    if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
                        return False
        
        if 'priority' in task and task['priority']:
            if task['priority'] not in ['Low', 'Medium', 'High']:
                return False
    
    return True
