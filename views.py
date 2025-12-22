def display_tasks(task_list, title="GOREVLER"):
    if len(task_list) == 0:
        print(f"\n{title.lower()} bulunamadi.\n")
        return
    
    print(f"\n{'='*80}")
    print(f"  {title} ({len(task_list)})")
    print(f"{'='*80}")
    
    header = "ID".ljust(10) + "Baslik".ljust(30) + "Durum".ljust(15) + "Oncelik".ljust(10) + "Bitis Tarihi".ljust(12)
    print(header)
    print("-"*80)
    
    for task in task_list:
        task_id = str(task.get('id', 'N/A'))[:8]
        task_title = task.get('title', 'Basliksiz')[:28]
        status = task.get('status', 'pending')
        priority = task.get('priority', 'Medium')
        due_date = task.get('due_date', 'N/A')
        
        status_icons = {
            'pending': '[Bekliyor]',
            'in_progress': '[Devam Ediyor]',
            'completed': '[Tamamlandi]',
            'archived': '[Arsivlendi]'
        }
        status_display = status_icons.get(status, '[Bilinmiyor]')
        
        row = task_id.ljust(10) + task_title.ljust(30) + status_display.ljust(15) + priority.ljust(10) + due_date.ljust(12)
        print(row)
    
    print("="*80 + "\n")


def display_categories(categories_list):
    if len(categories_list) == 0:
        print("\nKategori bulunamadi.\n")
        return
    
    print("\n" + "="*60)
    print("  KATEGORILER")
    print("="*60)
    
    for cat in categories_list:
        name = cat.get('name', 'N/A')
        description = cat.get('description', '')[:30]
        print(f"  {name.ljust(20)}{description}")
    
    print("="*60 + "\n")


def display_summary(summary_dict):
    print("\n" + "="*60)
    print("  KATEGORI OZETI")
    print("="*60)
    
    for category, data in summary_dict.items():
        print(f"\n{category}:")
        print(f"  Toplam: {data.get('total', 0)}")
        print(f"  Bekliyor: {data.get('pending', 0)}")
        print(f"  Devam Ediyor: {data.get('in_progress', 0)}")
        print(f"  Tamamlandi: {data.get('completed', 0)}")
    
    print("="*60 + "\n")


def display_stats(stats_dict):
    print("\n" + "="*60)
    print("  VERIMLILIK ISTATISTIKLERI")
    print("="*60)
    print(f"Toplam Gorev: {stats_dict.get('total_tasks', 0)}")
    print(f"Tamamlanan: {stats_dict.get('completed_tasks', 0)}")
    print(f"Bekleyen: {stats_dict.get('pending_tasks', 0)}")
    print(f"Devam Eden: {stats_dict.get('in_progress_tasks', 0)}")
    
    completion_rate = stats_dict.get('completion_rate', 0.0)
    print(f"\nTamamlanma Orani: {completion_rate:.1%}")
    
    print(f"\nBu Hafta: {stats_dict.get('tasks_completed_this_week', 0)} gorev tamamlandi")
    print(f"Gecen Hafta: {stats_dict.get('tasks_completed_last_week', 0)} gorev tamamlandi")
    
    avg_time = stats_dict.get('average_completion_time_days', 0)
    print(f"\nOrtalama Tamamlanma Suresi: {avg_time:.1f} gun")
    
    category_trends = stats_dict.get('category_trends', {})
    if len(category_trends) > 0:
        print("\nKategori Trendleri:")
        for cat, count in category_trends.items():
            print(f"  {cat}: {count} tamamlandi")
    
    print("="*60 + "\n")

