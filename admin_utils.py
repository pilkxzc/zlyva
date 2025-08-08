import json
import sqlite3
from datetime import datetime, timedelta
from database import Database
from scheduler import PostScheduler

class AdminUtils:
    def __init__(self):
        self.db = Database()
        self.scheduler = PostScheduler()
    
    def get_statistics(self):
        """Отримання статистики бота"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        # Загальна кількість користувачів
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        
        # Кількість активних користувачів за останній тиждень
        week_ago = datetime.now() - timedelta(days=7)
        cursor.execute('SELECT COUNT(*) FROM users WHERE joined_at > ?', (week_ago,))
        new_users_week = cursor.fetchone()[0]
        
        # Кількість пропозицій постів
        cursor.execute('SELECT COUNT(*) FROM post_proposals WHERE status = "pending"')
        pending_proposals = cursor.fetchone()[0]
        
        # Кількість звернень підтримки
        cursor.execute('SELECT COUNT(*) FROM support_tickets WHERE status = "open"')
        open_tickets = cursor.fetchone()[0]
        
        # Кількість запланованих постів
        cursor.execute('SELECT COUNT(*) FROM scheduled_posts WHERE status = "pending"')
        scheduled_posts = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_users': total_users,
            'new_users_week': new_users_week,
            'pending_proposals': pending_proposals,
            'open_tickets': open_tickets,
            'scheduled_posts': scheduled_posts
        }
    
    def schedule_post_with_time(self, content, scheduled_time_str, media_files=None):
        """Планування поста на конкретний час"""
        try:
            # Парсинг часу (формат: "YYYY-MM-DD HH:MM")
            scheduled_time = datetime.strptime(scheduled_time_str, "%Y-%m-%d %H:%M")
            
            # Перевірка, що час в майбутньому
            if scheduled_time <= datetime.now():
                return False, "Час публікації повинен бути в майбутньому"
            
            # Додавання поста в базу даних
            post_id = self.db.add_scheduled_post(content, media_files, scheduled_time.isoformat())
            
            return True, f"Пост заплановано на {scheduled_time_str} (ID: {post_id})"
            
        except ValueError:
            return False, "Неправильний формат часу. Використовуйте: YYYY-MM-DD HH:MM"
    
    def get_user_info(self, user_id):
        """Отримання інформації про користувача"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, first_name, last_name, joined_at, is_subscribed
            FROM users WHERE user_id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        
        if user:
            # Отримання статистики користувача
            cursor.execute('''
                SELECT COUNT(*) FROM post_proposals WHERE user_id = ?
            ''', (user_id,))
            proposals_count = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT COUNT(*) FROM support_tickets WHERE user_id = ?
            ''', (user_id,))
            tickets_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'user_id': user[0],
                'username': user[1],
                'first_name': user[2],
                'last_name': user[3],
                'joined_at': user[4],
                'is_subscribed': user[5],
                'proposals_count': proposals_count,
                'tickets_count': tickets_count
            }
        
        conn.close()
        return None
    
    def search_users(self, query):
        """Пошук користувачів за іменем або username"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, first_name, last_name, joined_at
            FROM users 
            WHERE username LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            LIMIT 10
        ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
        
        users = cursor.fetchall()
        conn.close()
        
        return users
    
    def export_data(self, data_type):
        """Експорт даних"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        if data_type == "users":
            cursor.execute('''
                SELECT user_id, username, first_name, last_name, joined_at, is_subscribed
                FROM users ORDER BY joined_at DESC
            ''')
            columns = ['user_id', 'username', 'first_name', 'last_name', 'joined_at', 'is_subscribed']
        
        elif data_type == "proposals":
            cursor.execute('''
                SELECT id, user_id, username, content, status, created_at
                FROM post_proposals ORDER BY created_at DESC
            ''')
            columns = ['id', 'user_id', 'username', 'content', 'status', 'created_at']
        
        elif data_type == "tickets":
            cursor.execute('''
                SELECT id, user_id, username, message, status, created_at
                FROM support_tickets ORDER BY created_at DESC
            ''')
            columns = ['id', 'user_id', 'username', 'message', 'status', 'created_at']
        
        else:
            conn.close()
            return None
        
        data = cursor.fetchall()
        conn.close()
        
        # Конвертація в список словників
        result = []
        for row in data:
            result.append(dict(zip(columns, row)))
        
        return result
    
    def backup_database(self):
        """Створення резервної копії бази даних"""
        import shutil
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"backup_{timestamp}.db"
        
        try:
            shutil.copy2(self.db.db_path, backup_path)
            return True, f"Резервна копія створена: {backup_path}"
        except Exception as e:
            return False, f"Помилка створення резервної копії: {e}"
    
    def cleanup_old_data(self, days=30):
        """Очищення старих даних"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Видалення старих запланованих постів
        cursor.execute('''
            DELETE FROM scheduled_posts 
            WHERE status = 'sent' AND created_at < ?
        ''', (cutoff_date,))
        deleted_posts = cursor.rowcount
        
        # Видалення старих звернень підтримки
        cursor.execute('''
            DELETE FROM support_tickets 
            WHERE status = 'closed' AND created_at < ?
        ''', (cutoff_date,))
        deleted_tickets = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return {
            'deleted_posts': deleted_posts,
            'deleted_tickets': deleted_tickets
        } 