def get_next_task_id(tasks):
    if len(tasks) == 0:
        return "1"
    
    max_id = 0
    for task in tasks:
        try:
            task_id = int(task.get('id', '0'))
            if task_id > max_id:
                max_id = task_id
        except:
            continue
    
    return str(max_id + 1)


def get_current_date():
    import time
    return time.strftime('%Y-%m-%d')


def create_task(tasks, task_data):
    task_id = get_next_task_id(tasks)
    now = get_current_date()
    
    task = {
        'id': task_id,
        'title': task_data.get('title', 'Basliksiz Gorev'),
        'description': task_data.get('description', ''),
        'category': task_data.get('category', ''),
        'priority': task_data.get('priority', 'Medium'),
        'status': task_data.get('status', 'pending'),
        'due_date': task_data.get('due_date', ''),
        'created_at': now,
        'updated_at': now,
        'completed_at': None,
        'subtasks': task_data.get('subtasks', [])
    }
    
    if task['priority'] not in ['Low', 'Medium', 'High']:
        task['priority'] = 'Medium'
    
    if task['status'] not in ['pending', 'in_progress', 'completed', 'archived']:
        task['status'] = 'pending'
    
    tasks.append(task)
    return task


def update_task(tasks, task_id, updates):
    task = find_task_by_id(tasks, task_id)
    if not task:
        raise ValueError(f"ID {task_id} ile gorev bulunamadi")
    
    allowed_fields = ['title', 'description', 'category', 'priority', 
                     'status', 'due_date', 'subtasks']
    
    for field, value in updates.items():
        if field in allowed_fields:
            task[field] = value
    
    if 'priority' in updates and task['priority'] not in ['Low', 'Medium', 'High']:
        task['priority'] = 'Medium'
    
    if 'status' in updates and task['status'] not in ['pending', 'in_progress', 'completed', 'archived']:
        task['status'] = 'pending'
    
    task['updated_at'] = get_current_date()
    
    return task


def delete_task(tasks, task_id):
    task = find_task_by_id(tasks, task_id)
    if task:
        tasks.remove(task)
        return True
    return False


def mark_task_status(tasks, task_id, status):
    if status not in ['pending', 'in_progress', 'completed', 'archived']:
        raise ValueError(f"Gecersiz durum: {status}")
    
    task = find_task_by_id(tasks, task_id)
    if not task:
        raise ValueError(f"ID {task_id} ile gorev bulunamadi")
    
    old_status = task.get('status', 'pending')
    task['status'] = status
    task['updated_at'] = get_current_date()
    
    if status == 'completed':
        task['completed_at'] = get_current_date()
    elif old_status == 'completed' and status != 'completed':
        task['completed_at'] = None
    
    return task


def add_subtask(tasks, task_id, subtask_data):
    task = find_task_by_id(tasks, task_id)
    if not task:
        raise ValueError(f"ID {task_id} ile gorev bulunamadi")
    
    if 'subtasks' not in task:
        task['subtasks'] = []
    
    subtask = {
        'id': str(len(task['subtasks']) + 1),
        'title': subtask_data.get('title', 'Basliksiz Alt Gorev'),
        'description': subtask_data.get('description', ''),
        'status': subtask_data.get('status', 'pending'),
        'created_at': get_current_date()
    }
    
    task['subtasks'].append(subtask)
    task['updated_at'] = get_current_date()
    
    return task


def filter_tasks(tasks, status=None, category=None, due_before=None):
    filtered = tasks
    
    if status:
        new_filtered = []
        for t in filtered:
            if t.get('status') == status:
                new_filtered.append(t)
        filtered = new_filtered
    
    if category:
        new_filtered = []
        for t in filtered:
            if t.get('category') == category:
                new_filtered.append(t)
        filtered = new_filtered
    
    if due_before:
        new_filtered = []
        for t in filtered:
            due_date_str = t.get('due_date')
            if due_date_str:
                if compare_dates(due_date_str, due_before) <= 0:
                    new_filtered.append(t)
        filtered = new_filtered
    
    return filtered


def compare_dates(date1_str, date2_str):
    parts1 = date1_str.split('-')
    parts2 = date2_str.split('-')
    
    if len(parts1) != 3 or len(parts2) != 3:
        return 0
    
    try:
        year1 = int(parts1[0])
        month1 = int(parts1[1])
        day1 = int(parts1[2])
        year2 = int(parts2[0])
        month2 = int(parts2[1])
        day2 = int(parts2[2])
        
        if year1 < year2:
            return -1
        elif year1 > year2:
            return 1
        elif month1 < month2:
            return -1
        elif month1 > month2:
            return 1
        elif day1 < day2:
            return -1
        elif day1 > day2:
            return 1
        else:
            return 0
    except:
        return 0


def search_tasks(tasks, query):
    query_lower = query.lower()
    results = []
    
    for task in tasks:
        title = task.get('title', '').lower()
        description = task.get('description', '').lower()
        
        if query_lower in title or query_lower in description:
            results.append(task)
    
    return results


def summarize_by_category(tasks):
    summary = {}
    
    for task in tasks:
        category = task.get('category', 'Kategorisiz')
        
        if category not in summary:
            summary[category] = {
                'total': 0,
                'pending': 0,
                'in_progress': 0,
                'completed': 0,
                'tasks': []
            }
        
        summary[category]['total'] += 1
        status = task.get('status', 'pending')
        if status in summary[category]:
            summary[category][status] += 1
        
        summary[category]['tasks'].append(task['id'])
    
    return summary


def upcoming_tasks(tasks, within_days):
    today = get_current_date()
    upcoming = []
    
    for task in tasks:
        due_date_str = task.get('due_date')
        if due_date_str:
            days_diff = days_between_dates(today, due_date_str)
            if days_diff >= 0 and days_diff <= within_days:
                upcoming.append(task)
    
    for i in range(len(upcoming)):
        for j in range(i + 1, len(upcoming)):
            if compare_dates(upcoming[i].get('due_date', ''), upcoming[j].get('due_date', '')) > 0:
                temp = upcoming[i]
                upcoming[i] = upcoming[j]
                upcoming[j] = temp
    
    return upcoming


def days_between_dates(date1_str, date2_str):
    parts1 = date1_str.split('-')
    parts2 = date2_str.split('-')
    
    if len(parts1) != 3 or len(parts2) != 3:
        return 0
    
    try:
        year1 = int(parts1[0])
        month1 = int(parts1[1])
        day1 = int(parts1[2])
        year2 = int(parts2[0])
        month2 = int(parts2[1])
        day2 = int(parts2[2])
        
        days1 = year1 * 365 + month1 * 30 + day1
        days2 = year2 * 365 + month2 * 30 + day2
        
        return days2 - days1
    except:
        return 0


def find_task_by_id(tasks, task_id):
    for task in tasks:
        if task.get('id') == task_id:
            return task
    return None


def get_overdue_tasks(tasks):
    today = get_current_date()
    overdue = []
    
    for task in tasks:
        due_date_str = task.get('due_date')
        status = task.get('status', 'pending')
        
        if due_date_str and status != 'completed':
            if compare_dates(due_date_str, today) < 0:
                overdue.append(task)
    
    return overdue
