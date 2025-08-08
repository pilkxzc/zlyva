import asyncio
import schedule
import time
import sqlite3
from datetime import datetime
from telegram import Bot
from database import Database
from config import BOT_TOKEN, CHANNEL_ID

class PostScheduler:
    def __init__(self):
        self.bot = Bot(token=BOT_TOKEN)
        self.db = Database()
        self.is_running = False
    
    async def send_scheduled_post(self, post_id, content, media_files=None):
        """Відправка запланованого поста"""
        try:
            if media_files:
                # Логіка для відправки медіа файлів
                await self.bot.send_message(chat_id=CHANNEL_ID, text=content)
            else:
                await self.bot.send_message(chat_id=CHANNEL_ID, text=content)
            
            # Оновлення статусу поста
            self.db.update_post_status(post_id, 'sent')
            print(f"Пост {post_id} успішно відправлено")
            
        except Exception as e:
            print(f"Помилка відправки поста {post_id}: {e}")
    
    def check_scheduled_posts(self):
        """Перевірка та відправка запланованих постів"""
        posts = self.db.get_scheduled_posts('pending')
        current_time = datetime.now()
        
        for post in posts:
            post_id, content, media_files, scheduled_time, status, created_at = post
            scheduled_datetime = datetime.fromisoformat(scheduled_time)
            
            if current_time >= scheduled_datetime:
                asyncio.create_task(self.send_scheduled_post(post_id, content, media_files))
    
    def start_scheduler(self):
        """Запуск планувальника"""
        self.is_running = True
        
        # Перевірка кожну хвилину
        schedule.every().minute.do(self.check_scheduled_posts)
        
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)
    
    def stop_scheduler(self):
        """Зупинка планувальника"""
        self.is_running = False
    
    def schedule_post(self, content, scheduled_time, media_files=None):
        """Планування нового поста"""
        return self.db.add_scheduled_post(content, media_files, scheduled_time)
    
    async def send_broadcast(self, message, user_ids=None):
        """Розсилка повідомлення всім користувачам"""
        if user_ids is None:
            # Отримання всіх користувачів з бази даних
            users = self.db.get_all_users()
            user_ids = [user[0] for user in users]
        
        for user_id in user_ids:
            try:
                await self.bot.send_message(chat_id=user_id, text=message)
                await asyncio.sleep(0.1)  # Невелика затримка щоб не перевантажити API
            except Exception as e:
                print(f"Помилка відправки користувачу {user_id}: {e}")

# Додавання методу для оновлення статусу поста в Database
def update_post_status(self, post_id, status):
    """Оновлення статусу поста"""
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE scheduled_posts SET status = ? WHERE id = ?
    ''', (status, post_id))
    
    conn.commit()
    conn.close()

# Додавання методу для отримання всіх користувачів
def get_all_users(self):
    """Отримання всіх користувачів"""
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT user_id FROM users WHERE is_subscribed = TRUE')
    users = cursor.fetchall()
    
    conn.close()
    return users

# Додавання методів до класу Database
Database.update_post_status = update_post_status
Database.get_all_users = get_all_users 