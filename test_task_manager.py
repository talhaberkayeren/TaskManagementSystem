import json
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

import activity
import categories
import storage
import tasks


class TestTaskManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.data_dir = os.path.join(self.test_dir, 'data')
        self.backup_dir = os.path.join(self.test_dir, 'backups')
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        
        self.test_tasks = []
        self.test_categories = []
    
    def tearDown(self):
        shutil.rmtree(self.test_dir)
    
    def test_task_creation(self):
        task_data = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'category': 'Testing',
            'priority': 'High',
            'due_date': '2024-12-31'
        }
        
        task = tasks.create_task(self.test_tasks, task_data)
        
        self.assertEqual(len(self.test_tasks), 1)
        self.assertEqual(task['title'], 'Test Task')
        self.assertEqual(task['description'], 'This is a test task')
        self.assertEqual(task['category'], 'Testing')
        self.assertEqual(task['priority'], 'High')
        self.assertEqual(task['status'], 'pending')
        self.assertIn('id', task)
        self.assertIn('created_at', task)
        self.assertIn('updated_at', task)
    
    def test_task_update(self):
        task = tasks.create_task(self.test_tasks, {
            'title': 'Original Title',
            'priority': 'Low'
        })
        task_id = task['id']
        
        updates = {
            'title': 'Updated Title',
            'priority': 'High',
            'description': 'New description'
        }
        updated_task = tasks.update_task(self.test_tasks, task_id, updates)
        
        self.assertEqual(updated_task['title'], 'Updated Title')
        self.assertEqual(updated_task['priority'], 'High')
        self.assertEqual(updated_task['description'], 'New description')
        self.assertIn('updated_at', updated_task)
        self.assertIsInstance(updated_task['updated_at'], str)
        self.assertGreaterEqual(updated_task['updated_at'], task['updated_at'])
    
    def test_task_deletion(self):
        task1 = tasks.create_task(self.test_tasks, {'title': 'Task 1'})
        task2 = tasks.create_task(self.test_tasks, {'title': 'Task 2'})
        
        self.assertEqual(len(self.test_tasks), 2)
        
        result = tasks.delete_task(self.test_tasks, task1['id'])
        self.assertTrue(result)
        self.assertEqual(len(self.test_tasks), 1)
        self.assertEqual(self.test_tasks[0]['id'], task2['id'])
        
        result = tasks.delete_task(self.test_tasks, 'nonexistent')
        self.assertFalse(result)
    
    def test_task_status_update(self):
        task = tasks.create_task(self.test_tasks, {'title': 'Test Task'})
        task_id = task['id']
        
        updated = tasks.mark_task_status(self.test_tasks, task_id, 'in_progress')
        self.assertEqual(updated['status'], 'in_progress')
        
        updated = tasks.mark_task_status(self.test_tasks, task_id, 'completed')
        self.assertEqual(updated['status'], 'completed')
        self.assertIsNotNone(updated['completed_at'])
        
        updated = tasks.mark_task_status(self.test_tasks, task_id, 'pending')
        self.assertEqual(updated['status'], 'pending')
        self.assertIsNone(updated['completed_at'])
    
    def test_task_filtering_by_status(self):
        tasks.create_task(self.test_tasks, {'title': 'Task 1', 'status': 'pending'})
        tasks.create_task(self.test_tasks, {'title': 'Task 2', 'status': 'completed'})
        tasks.create_task(self.test_tasks, {'title': 'Task 3', 'status': 'pending'})
        
        pending = tasks.filter_tasks(self.test_tasks, status='pending')
        self.assertEqual(len(pending), 2)
        
        completed = tasks.filter_tasks(self.test_tasks, status='completed')
        self.assertEqual(len(completed), 1)
    
    def test_task_filtering_by_category(self):
        tasks.create_task(self.test_tasks, {'title': 'Task 1', 'category': 'Work'})
        tasks.create_task(self.test_tasks, {'title': 'Task 2', 'category': 'Personal'})
        tasks.create_task(self.test_tasks, {'title': 'Task 3', 'category': 'Work'})
        
        work_tasks = tasks.filter_tasks(self.test_tasks, category='Work')
        self.assertEqual(len(work_tasks), 2)
        
        personal_tasks = tasks.filter_tasks(self.test_tasks, category='Personal')
        self.assertEqual(len(personal_tasks), 1)
    
    def test_task_search(self):
        tasks.create_task(self.test_tasks, {
            'title': 'Buy groceries',
            'description': 'Milk, eggs, bread'
        })
        tasks.create_task(self.test_tasks, {
            'title': 'Finish project',
            'description': 'Complete the task manager'
        })
        tasks.create_task(self.test_tasks, {
            'title': 'Call dentist',
            'description': 'Schedule appointment'
        })
        
        results = tasks.search_tasks(self.test_tasks, 'groceries')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['title'], 'Buy groceries')
        
        results = tasks.search_tasks(self.test_tasks, 'project')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['title'], 'Finish project')
    
    def test_task_persistence(self):
        tasks.create_task(self.test_tasks, {'title': 'Task 1'})
        tasks.create_task(self.test_tasks, {'title': 'Task 2'})
        
        storage.save_state(self.data_dir, self.test_tasks, self.test_categories, [])
        
        loaded_tasks, loaded_categories, loaded_log = storage.load_state(self.data_dir)
        
        self.assertEqual(len(loaded_tasks), 2)
        self.assertEqual(loaded_tasks[0]['title'], 'Task 1')
        self.assertEqual(loaded_tasks[1]['title'], 'Task 2')
    
    def test_backup_restoration(self):
        tasks.create_task(self.test_tasks, {'title': 'Task 1'})
        storage.save_state(self.data_dir, self.test_tasks, self.test_categories, [])
        
        backup_files = storage.backup_state(self.data_dir, self.backup_dir)
        self.assertGreater(len(backup_files), 0)
        
        tasks_file = os.path.join(self.data_dir, 'tasks.json')
        with open(tasks_file, 'w') as f:
            f.write('invalid json{')
        
        loaded_tasks, _, _ = storage.load_state(self.data_dir)
        self.assertTrue(os.path.exists(tasks_file))
    
    def test_task_schema_validation(self):
        valid_task = {
            'id': '123',
            'title': 'Test',
            'status': 'pending',
            'created_at': '2024-01-01'
        }
        self.assertTrue(storage.validate_task_schema([valid_task]))
        
        invalid_task = {
            'id': '123',
            'title': 'Test'
        }
        self.assertFalse(storage.validate_task_schema([invalid_task]))
        
        invalid_status = {
            'id': '123',
            'title': 'Test',
            'status': 'invalid_status',
            'created_at': '2024-01-01'
        }
        self.assertFalse(storage.validate_task_schema([invalid_status]))
    
    def test_category_management(self):
        cat1 = categories.add_category(self.test_categories, {
            'name': 'Work',
            'description': 'Work-related tasks'
        })
        self.assertEqual(len(self.test_categories), 1)
        self.assertEqual(cat1['name'], 'Work')
        
        with self.assertRaises(ValueError):
            categories.add_category(self.test_categories, {'name': 'Work'})
        
        updated = categories.update_category(self.test_categories, cat1['id'], {
            'description': 'Updated description'
        })
        self.assertEqual(updated['description'], 'Updated description')
        
        result = categories.delete_category(self.test_categories, cat1['id'], [])
        self.assertTrue(result)
        self.assertEqual(len(self.test_categories), 0)
    
    def test_category_deletion_with_tasks(self):
        cat = categories.add_category(self.test_categories, {'name': 'Work'})
        
        task = tasks.create_task(self.test_tasks, {
            'title': 'Task',
            'category': 'Work'
        })
        
        with self.assertRaises(ValueError):
            categories.delete_category(self.test_categories, cat['id'], self.test_tasks)
    
    def test_activity_logging(self):
        log_path = os.path.join(self.data_dir, 'activity.log')
        
        event1 = {
            'action': 'task_created',
            'task_id': '123',
            'summary': 'Created test task'
        }
        activity.log_activity(log_path, event1)
        
        event2 = {
            'action': 'task_completed',
            'task_id': '123',
            'summary': 'Completed test task'
        }
        activity.log_activity(log_path, event2)
        
        log_entries = activity.load_activity(log_path)
        self.assertEqual(len(log_entries), 2)
        self.assertEqual(log_entries[0]['action'], 'task_created')
        self.assertEqual(log_entries[1]['action'], 'task_completed')
    
    def test_productivity_stats(self):
        task1 = tasks.create_task(self.test_tasks, {
            'title': 'Task 1',
            'status': 'completed',
            'created_at': '2024-01-01',
            'completed_at': '2024-01-05'
        })
        task2 = tasks.create_task(self.test_tasks, {
            'title': 'Task 2',
            'status': 'pending'
        })
        task3 = tasks.create_task(self.test_tasks, {
            'title': 'Task 3',
            'status': 'completed',
            'category': 'Work'
        })
        
        stats = activity.productivity_stats(self.test_tasks, [])
        
        self.assertEqual(stats['total_tasks'], 3)
        self.assertEqual(stats['completed_tasks'], 2)
        self.assertEqual(stats['pending_tasks'], 1)
        self.assertGreater(stats['completion_rate'], 0)
        self.assertIn('Work', stats['category_trends'])


if __name__ == '__main__':
    unittest.main(verbosity=2)

