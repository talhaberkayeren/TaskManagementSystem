import json
import os


def get_next_category_id(categories):
    if len(categories) == 0:
        return "1"
    
    max_id = 0
    for cat in categories:
        try:
            cat_id = int(cat.get('id', '0'))
            if cat_id > max_id:
                max_id = cat_id
        except:
            continue
    
    return str(max_id + 1)


def load_categories(path):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []


def save_categories(path, categories):
    dir_path = os.path.dirname(path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(categories, f, indent=2, ensure_ascii=False)


def add_category(categories, category_data):
    name = category_data.get('name', '').strip()
    if not name:
        raise ValueError("Category name is required")
    
    for cat in categories:
        if cat.get('name') == name:
            raise ValueError(f"Category '{name}' already exists")
    
    category = {
        'id': get_next_category_id(categories),
        'name': name,
        'description': category_data.get('description', ''),
        'color': category_data.get('color', 'white'),
        'default_priority': category_data.get('default_priority', 'Medium'),
        'created_at': category_data.get('created_at', '')
    }
    
    if category['default_priority'] not in ['Low', 'Medium', 'High']:
        category['default_priority'] = 'Medium'
    
    categories.append(category)
    return category


def update_category(categories, category_id, updates):
    category = find_category_by_id(categories, category_id)
    if not category:
        raise ValueError(f"Category with ID {category_id} not found")
    
    if 'name' in updates:
        new_name = updates['name'].strip()
        if new_name != category['name']:
            for cat in categories:
                if cat.get('name') == new_name and cat.get('id') != category_id:
                    raise ValueError(f"Category name '{new_name}' already exists")
            category['name'] = new_name
    
    allowed_fields = ['description', 'color', 'default_priority']
    for field in allowed_fields:
        if field in updates:
            category[field] = updates[field]
    
    if 'default_priority' in updates:
        if category['default_priority'] not in ['Low', 'Medium', 'High']:
            category['default_priority'] = 'Medium'
    
    return category


def delete_category(categories, category_id, tasks):
    category = find_category_by_id(categories, category_id)
    if not category:
        return False
    
    category_name = category.get('name', '')
    
    tasks_using_category = []
    for t in tasks:
        if t.get('category') == category_name:
            tasks_using_category.append(t)
    
    if len(tasks_using_category) > 0:
        raise ValueError(
            f"Cannot delete category '{category_name}': "
            f"{len(tasks_using_category)} task(s) still use it. "
            f"Reassign tasks first."
        )
    
    categories.remove(category)
    return True


def find_category_by_id(categories, category_id):
    for category in categories:
        if category.get('id') == category_id:
            return category
    return None


def find_category_by_name(categories, name):
    for category in categories:
        if category.get('name') == name:
            return category
    return None


def get_category_names(categories):
    names = []
    for cat in categories:
        name = cat.get('name', '')
        if name:
            names.append(name)
    return names
