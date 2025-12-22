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
            print("  GUNLUK OZET")
            print("="*60)
            if len(overdue) > 0:
                print(f"\nGECIKMIS GOREVLER ({len(overdue)}):")
                for i in range(min(5, len(overdue))):
                    task = overdue[i]
                    print(f"   - {task.get('title', 'Basliksiz')} (Bitis: {task.get('due_date', 'N/A')})")
                if len(overdue) > 5:
                    print(f"   ... ve {len(overdue) - 5} tane daha")
            
            if len(due_today_list) > 0:
                print(f"\nBUGUN BITECEKLER ({len(due_today_list)}):")
                for i in range(min(5, len(due_today_list))):
                    task = due_today_list[i]
                    print(f"   - {task.get('title', 'Basliksiz')}")
                if len(due_today_list) > 5:
                    print(f"   ... ve {len(due_today_list) - 5} tane daha")
            print("="*60 + "\n")
    
    def add_task(self):
        print("\n--- Yeni Gorev Ekle ---")
        title = input("Baslik: ").strip()
        if not title:
            print("Hata: Baslik gerekli!")
            return
        
        description = input("Aciklama (opsiyonel): ").strip()
        
        if len(self.categories_list) > 0:
            print("\nMevcut kategoriler:")
            for i in range(len(self.categories_list)):
                cat = self.categories_list[i]
                print(f"  {i+1}. {cat.get('name', 'N/A')}")
            cat_choice = input("\nKategori (numara veya isim, opsiyonel): ").strip()
            category = ""
            if cat_choice:
                if cat_choice.isdigit():
                    idx = int(cat_choice) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        category = self.categories_list[idx].get('name', '')
                else:
                    category = cat_choice
        else:
            category = input("Kategori (opsiyonel): ").strip()
        
        priority = input("Oncelik (Low/Medium/High, varsayilan: Medium): ").strip()
        priority_lower = priority.lower()
        if priority_lower == 'low':
            priority = 'Low'
        elif priority_lower == 'medium':
            priority = 'Medium'
        elif priority_lower == 'high':
            priority = 'High'
        else:
            priority = 'Medium'
        
        due_date = input("Bitis tarihi (YYYY-MM-DD, opsiyonel): ").strip()
        if due_date:
            if not validate_date_format(due_date):
                print("Hata: Gecersiz tarih formati! YYYY-MM-DD kullanin")
                return
        
        task_data = {
            'title': title,
            'description': description,
            'category': category,
            'priority': priority,
            'due_date': due_date
        }
        
        new_task = tasks.create_task(self.tasks_list, task_data)
        self.log_event('task_created', new_task['id'], f"Gorev olusturuldu: {title}")
        self.save_data()
        print(f"\nBasarili! Gorev ID ile olusturuldu: {new_task['id']}\n")
    
    def view_tasks(self):
        print("\n--- Gorevleri Goruntule ---")
        print("1. Tum gorevler")
        print("2. Bekleyen gorevler")
        print("3. Devam eden gorevler")
        print("4. Tamamlanan gorevler")
        print("5. Gecikmis gorevler")
        print("6. Yaklasan gorevler (sonraki 7 gun)")
        print("7. Kategoriye gore filtrele")
        print("8. Gorev ara")
        
        choice = input("\nSecenek secin: ").strip()
        
        if choice == '1':
            views.display_tasks(self.tasks_list, "TUM GOREVLER")
        elif choice == '2':
            filtered = tasks.filter_tasks(self.tasks_list, status='pending')
            views.display_tasks(filtered, "BEKLEYEN GOREVLER")
        elif choice == '3':
            filtered = tasks.filter_tasks(self.tasks_list, status='in_progress')
            views.display_tasks(filtered, "DEVAM EDEN GOREVLER")
        elif choice == '4':
            filtered = tasks.filter_tasks(self.tasks_list, status='completed')
            views.display_tasks(filtered, "TAMAMLANAN GOREVLER")
        elif choice == '5':
            overdue = tasks.get_overdue_tasks(self.tasks_list)
            views.display_tasks(overdue, "GECIKMIS GOREVLER")
        elif choice == '6':
            upcoming = tasks.upcoming_tasks(self.tasks_list, 7)
            views.display_tasks(upcoming, "YAKLASAN GOREVLER (SONRAKI 7 GUN)")
        elif choice == '7':
            if len(self.categories_list) == 0:
                print("\nHata: Kategori bulunamadi!")
                return
            print("\nMevcut kategoriler:")
            for i in range(len(self.categories_list)):
                cat = self.categories_list[i]
                print(f"  {i+1}. {cat.get('name', 'N/A')}")
            cat_choice = input("\nKategori secin (numara veya isim): ").strip()
            category = ""
            if cat_choice.isdigit():
                idx = int(cat_choice) - 1
                if idx >= 0 and idx < len(self.categories_list):
                    category = self.categories_list[idx].get('name', '')
            else:
                category = cat_choice
            if category:
                filtered = tasks.filter_tasks(self.tasks_list, category=category)
                views.display_tasks(filtered, f"KATEGORI: {category}")
        elif choice == '8':
            query = input("Arama sorgusu: ").strip()
            if query:
                results = tasks.search_tasks(self.tasks_list, query)
                views.display_tasks(results, f"ARAMA SONUCLARI: '{query}'")
    
    def update_task(self):
        task_id = input("\nGorev ID girin: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Hata: ID {task_id} ile gorev bulunamadi!")
            return
        
        print(f"\nGorev guncelleniyor: {task.get('title')}")
        print("Alanlari bos birakmak icin Enter'a basin.\n")
        
        updates = {}
        
        title = input(f"Baslik [{task.get('title')}]: ").strip()
        if title:
            updates['title'] = title
        
        description = input(f"Aciklama [{task.get('description', '')}]: ").strip()
        if description or task.get('description'):
            updates['description'] = description if description else task.get('description', '')
        
        category = input(f"Kategori [{task.get('category', '')}]: ").strip()
        if category or task.get('category'):
            updates['category'] = category if category else task.get('category', '')
        
        priority = input(f"Oncelik (Low/Medium/High) [{task.get('priority', 'Medium')}]: ").strip()
        if priority:
            priority_lower = priority.lower()
            if priority_lower == 'low':
                updates['priority'] = 'Low'
            elif priority_lower == 'medium':
                updates['priority'] = 'Medium'
            elif priority_lower == 'high':
                updates['priority'] = 'High'
        
        due_date = input(f"Bitis tarihi (YYYY-MM-DD) [{task.get('due_date', '')}]: ").strip()
        if due_date:
            if validate_date_format(due_date):
                updates['due_date'] = due_date
            else:
                print("Hata: Gecersiz tarih formati! Guncelleme iptal edildi.")
                return
        
        if len(updates) > 0:
            tasks.update_task(self.tasks_list, task_id, updates)
            self.log_event('task_updated', task_id, f"Gorev guncellendi: {task.get('title')}")
            self.save_data()
            print("\nBasarili! Gorev guncellendi.\n")
        else:
            print("\nDegisiklik yapilmadi.\n")
    
    def delete_task(self):
        task_id = input("\nSilinecek gorev ID girin: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Hata: ID {task_id} ile gorev bulunamadi!")
            return
        
        print(f"\nSilinecek gorev: {task.get('title')}")
        confirm = input("Emin misiniz? (evet/hayir): ").strip().lower()
        
        if confirm == 'evet':
            tasks.delete_task(self.tasks_list, task_id)
            self.log_event('task_deleted', task_id, f"Gorev silindi: {task.get('title')}")
            self.save_data()
            print("\nBasarili! Gorev silindi.\n")
        else:
            print("\nSilme iptal edildi.\n")
    
    def mark_status(self):
        task_id = input("\nGorev ID girin: ").strip()
        task = tasks.find_task_by_id(self.tasks_list, task_id)
        
        if not task:
            print(f"Hata: ID {task_id} ile gorev bulunamadi!")
            return
        
        print(f"\nMevcut durum: {task.get('status')}")
        print("1. pending")
        print("2. in_progress")
        print("3. completed")
        print("4. archived")
        
        choice = input("\nYeni durum secin: ").strip()
        status_map = {'1': 'pending', '2': 'in_progress', '3': 'completed', '4': 'archived'}
        
        if choice in status_map:
            new_status = status_map[choice]
            tasks.mark_task_status(self.tasks_list, task_id, new_status)
            self.log_event('task_status_changed', task_id, f"Durum degisti: {new_status}")
            self.save_data()
            print(f"\nBasarili! Gorev durumu {new_status} olarak guncellendi.\n")
        else:
            print("\nHata: Gecersiz secim!\n")
    
    def manage_categories(self):
        while True:
            print("\n--- Kategori Yonetimi ---")
            print("1. Kategorileri listele")
            print("2. Kategori ekle")
            print("3. Kategori guncelle")
            print("4. Kategori sil")
            print("5. Ana menuye don")
            
            choice = input("\nSecenek secin: ").strip()
            
            if choice == '1':
                if len(self.categories_list) == 0:
                    print("\nKategori bulunamadi.\n")
                else:
                    views.display_categories(self.categories_list)
            
            elif choice == '2':
                name = input("\nKategori adi: ").strip()
                if not name:
                    print("Hata: Ad gerekli!")
                    continue
                description = input("Aciklama (opsiyonel): ").strip()
                color = input("Renk (opsiyonel): ").strip()
                if not color:
                    color = 'beyaz'
                
                try:
                    new_cat = categories.add_category(self.categories_list, {
                        'name': name,
                        'description': description,
                        'color': color
                    })
                    self.save_data()
                    print(f"\nBasarili! '{name}' kategorisi olusturuldu.\n")
                except ValueError as e:
                    print(f"\nHata: {e}\n")
            
            elif choice == '3':
                if len(self.categories_list) == 0:
                    print("\nHata: Kategori bulunamadi!")
                    continue
                print("\nMevcut kategoriler:")
                for i in range(len(self.categories_list)):
                    cat = self.categories_list[i]
                    print(f"  {i+1}. {cat.get('name', 'N/A')}")
                cat_id = input("\nKategori ID veya numara girin: ").strip()
                if cat_id.isdigit():
                    idx = int(cat_id) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        cat_id = self.categories_list[idx].get('id')
                
                cat = categories.find_category_by_id(self.categories_list, cat_id)
                if not cat:
                    print("Hata: Kategori bulunamadi!")
                    continue
                
                description = input(f"Aciklama [{cat.get('description', '')}]: ").strip()
                updates = {}
                if description:
                    updates['description'] = description
                
                try:
                    categories.update_category(self.categories_list, cat_id, updates)
                    self.save_data()
                    print("\nBasarili! Kategori guncellendi.\n")
                except ValueError as e:
                    print(f"\nHata: {e}\n")
            
            elif choice == '4':
                if len(self.categories_list) == 0:
                    print("\nHata: Kategori bulunamadi!")
                    continue
                print("\nMevcut kategoriler:")
                for i in range(len(self.categories_list)):
                    cat = self.categories_list[i]
                    print(f"  {i+1}. {cat.get('name', 'N/A')}")
                cat_id = input("\nKategori ID veya numara girin: ").strip()
                if cat_id.isdigit():
                    idx = int(cat_id) - 1
                    if idx >= 0 and idx < len(self.categories_list):
                        cat_id = self.categories_list[idx].get('id')
                
                try:
                    if categories.delete_category(self.categories_list, cat_id, self.tasks_list):
                        self.save_data()
                        print("\nBasarili! Kategori silindi.\n")
                except ValueError as e:
                    print(f"\nHata: {e}\n")
            
            elif choice == '5':
                break
    
    def view_analytics(self):
        stats = activity.productivity_stats(self.tasks_list, self.activity_log)
        views.display_stats(stats)
        
        export = input("Raporu disa aktar? (evet/hayir): ").strip().lower()
        if export == 'evet':
            import time
            filename = f"verimlilik_raporu_{int(time.time())}.json"
            report_path = activity.export_report(stats, filename)
            print(f"\nBasarili! Rapor suraya aktarildi: {report_path}\n")
    
    def backup_data(self):
        backup_files = storage.backup_state(self.base_dir, self.backup_dir)
        if len(backup_files) > 0:
            print(f"\nBasarili! {len(backup_files)} dosya yedeklendi.\n")
        else:
            print("\nHata: Yedeklenecek dosya yok!\n")
    
    def run(self):
        while True:
            print("\n" + "="*60)
            print("  GOREV YONETIM SISTEMI")
            print("="*60)
            print("1. Gorev Ekle")
            print("2. Gorevleri Goruntule")
            print("3. Gorev Guncelle")
            print("4. Gorev Sil")
            print("5. Gorev Durumu Degistir")
            print("6. Kategori Yonetimi")
            print("7. Istatistikleri Goruntule")
            print("8. Veri Yedekle")
            print("9. Cikis")
            print("="*60)
            
            choice = input("\nSecenek secin: ").strip()
            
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
                print("\nGule gule! Veriler kaydedildi.\n")
                break
            else:
                print("\nHata: Gecersiz secenek! Tekrar deneyin.\n")


def main():
    try:
        cli = TaskManagerCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\nKesildi. Veriler kaydediliyor...")
        cli.save_data()
        sys.exit(0)
    except Exception as e:
        print(f"\nHata: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
