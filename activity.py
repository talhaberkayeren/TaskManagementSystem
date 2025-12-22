import json
import os
import time


def get_current_timestamp():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def log_activity(log_path, event):
    dir_path = os.path.dirname(log_path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    if 'timestamp' not in event:
        event['timestamp'] = get_current_timestamp()
    
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(event, ensure_ascii=False) + '\n')


def load_activity(log_path):
    activity_log = []
    
    if os.path.exists(log_path):
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            activity_log.append(json.loads(line))
                        except:
                            continue
        except:
            pass
    
    return activity_log


def productivity_stats(tasks, activity_log):
    stats = {
        'total_tasks': len(tasks),
        'completed_tasks': 0,
        'pending_tasks': 0,
        'in_progress_tasks': 0,
        'tasks_completed_this_week': 0,
        'tasks_completed_last_week': 0,
        'average_completion_time_days': 0,
        'category_trends': {},
        'completion_rate': 0.0
    }
    
    for task in tasks:
        status = task.get('status', 'pending')
        if status == 'completed':
            stats['completed_tasks'] += 1
        elif status == 'pending':
            stats['pending_tasks'] += 1
        elif status == 'in_progress':
            stats['in_progress_tasks'] += 1
        
        category = task.get('category', 'Uncategorized')
        if status == 'completed':
            if category not in stats['category_trends']:
                stats['category_trends'][category] = 0
            stats['category_trends'][category] += 1
    
    if stats['total_tasks'] > 0:
        stats['completion_rate'] = stats['completed_tasks'] / stats['total_tasks']
    
    today = time.strftime('%Y-%m-%d')
    completion_times = []
    
    for task in tasks:
        if task.get('status') == 'completed':
            completed_at = task.get('completed_at')
            created_at = task.get('created_at')
            if completed_at and created_at:
                days = days_between_dates(created_at, completed_at)
                if days >= 0:
                    completion_times.append(days)
    
    if len(completion_times) > 0:
        total_days = 0
        for days in completion_times:
            total_days += days
        stats['average_completion_time_days'] = total_days / len(completion_times)
    
    return stats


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


def export_report(report, filename):
    reports_dir = 'reports'
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
    
    if not filename.endswith('.json'):
        filename += '.json'
    
    report_path = os.path.join(reports_dir, filename)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report_path


def get_recent_activities(activity_log, limit=10):
    sorted_log = []
    for entry in activity_log:
        sorted_log.append(entry)
    
    for i in range(len(sorted_log)):
        for j in range(i + 1, len(sorted_log)):
            timestamp1 = sorted_log[i].get('timestamp', '')
            timestamp2 = sorted_log[j].get('timestamp', '')
            if timestamp1 < timestamp2:
                temp = sorted_log[i]
                sorted_log[i] = sorted_log[j]
                sorted_log[j] = temp
    
    result = []
    for i in range(min(limit, len(sorted_log))):
        result.append(sorted_log[i])
    
    return result


def get_activities_by_action(activity_log, action):
    results = []
    for entry in activity_log:
        if entry.get('action') == action:
            results.append(entry)
    return results
