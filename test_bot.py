#!/usr/bin/env python3
"""
Тестування функцій бота
"""

import sys
import os
import sqlite3
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database
from admin_utils import AdminUtils
from datetime import datetime, timedelta

def test_database():
    """Тестування бази даних"""
    print("🧪 Тестування бази даних...")
    
    db = Database()
    
    # Тест додавання користувача
    db.add_user(123456, "test_user", "Test", "User")
    print("✅ Користувач доданий")
    
    # Тест додавання пропозиції поста
    proposal_id = db.add_post_proposal(123456, "test_user", "Тестовий пост")
    print(f"✅ Пропозиція поста додана (ID: {proposal_id})")
    
    # Тест додавання звернення підтримки
    ticket_id = db.add_support_ticket(123456, "test_user", "Тестове звернення")
    print(f"✅ Звернення підтримки додане (ID: {ticket_id})")
    
    # Тест додавання запланованого поста
    future_time = (datetime.now() + timedelta(hours=1)).isoformat()
    post_id = db.add_scheduled_post("Тестовий запланований пост", None, future_time)
    print(f"✅ Запланований пост доданий (ID: {post_id})")
    
    print("✅ Всі тести бази даних пройдені успішно!")

def test_admin_utils():
    """Тестування адмін утиліт"""
    print("\n🧪 Тестування адмін утиліт...")
    
    admin = AdminUtils()
    
    # Тест статистики
    stats = admin.get_statistics()
    print(f"✅ Статистика отримана: {stats}")
    
    # Тест планування поста
    future_time = (datetime.now() + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M")
    success, message = admin.schedule_post_with_time("Тестовий пост", future_time)
    print(f"✅ Планування поста: {message}")
    
    # Тест інформації про користувача
    user_info = admin.get_user_info(123456)
    if user_info:
        print(f"✅ Інформація про користувача: {user_info}")
    
    # Тест пошуку користувачів
    users = admin.search_users("test")
    print(f"✅ Пошук користувачів: знайдено {len(users)} користувачів")
    
    # Тест експорту даних
    users_data = admin.export_data("users")
    print(f"✅ Експорт користувачів: {len(users_data)} записів")
    
    print("✅ Всі тести адмін утиліт пройдені успішно!")

def test_scheduler():
    """Тестування планувальника"""
    print("\n🧪 Тестування планувальника...")
    
    from scheduler import PostScheduler
    
    scheduler = PostScheduler()
    
    # Тест отримання запланованих постів
    posts = scheduler.db.get_scheduled_posts('pending')
    print(f"✅ Заплановані пости: {len(posts)} постів")
    
    print("✅ Тести планувальника пройдені успішно!")

def cleanup_test_data():
    """Очищення тестових даних"""
    print("\n🧹 Очищення тестових даних...")
    
    db = Database()
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Видалення тестових даних
    cursor.execute('DELETE FROM users WHERE user_id = 123456')
    cursor.execute('DELETE FROM post_proposals WHERE user_id = 123456')
    cursor.execute('DELETE FROM support_tickets WHERE user_id = 123456')
    cursor.execute('DELETE FROM scheduled_posts WHERE content LIKE "%Тестовий%"')
    
    conn.commit()
    conn.close()
    
    print("✅ Тестові дані очищені!")

def main():
    """Головна функція тестування"""
    print("🚀 Початок тестування бота...\n")
    
    try:
        test_database()
        test_admin_utils()
        test_scheduler()
        
        print("\n🎉 Всі тести пройдені успішно!")
        
        # Питаємо чи очистити тестові дані
        response = input("\n🧹 Очистити тестові дані? (y/n): ")
        if response.lower() == 'y':
            cleanup_test_data()
        
    except Exception as e:
        print(f"\n❌ Помилка під час тестування: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 