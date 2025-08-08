import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Ініціалізація бази даних"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблиця для запланованих постів
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scheduled_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                media_files TEXT,
                scheduled_time DATETIME NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблиця для пропозицій постів від користувачів
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS post_proposals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                content TEXT NOT NULL,
                media_files TEXT,
                status TEXT DEFAULT 'pending',
                admin_comment TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблиця для звернень підтримки
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS support_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'open',
                admin_response TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблиця для користувачів
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_subscribed BOOLEAN DEFAULT TRUE
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_id, username, first_name, last_name):
        """Додавання нового користувача"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, first_name, last_name))
        
        conn.commit()
        conn.close()
    
    def add_scheduled_post(self, content, media_files=None, scheduled_time=None):
        """Додавання запланованого поста"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if media_files:
            media_files = json.dumps(media_files)
        
        cursor.execute('''
            INSERT INTO scheduled_posts (content, media_files, scheduled_time)
            VALUES (?, ?, ?)
        ''', (content, media_files, scheduled_time))
        
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return post_id
    
    def get_scheduled_posts(self, status='pending'):
        """Отримання запланованих постів"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM scheduled_posts WHERE status = ? ORDER BY scheduled_time
        ''', (status,))
        
        posts = cursor.fetchall()
        conn.close()
        return posts
    
    def add_post_proposal(self, user_id, username, content, media_files=None):
        """Додавання пропозиції поста"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if media_files:
            media_files = json.dumps(media_files)
        
        cursor.execute('''
            INSERT INTO post_proposals (user_id, username, content, media_files)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, content, media_files))
        
        proposal_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return proposal_id
    
    def get_post_proposals(self, status='pending'):
        """Отримання пропозицій постів"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM post_proposals WHERE status = ? ORDER BY created_at DESC
        ''', (status,))
        
        proposals = cursor.fetchall()
        conn.close()
        return proposals
    
    def update_proposal_status(self, proposal_id, status, admin_comment=None):
        """Оновлення статусу пропозиції"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE post_proposals SET status = ?, admin_comment = ?
            WHERE id = ?
        ''', (status, admin_comment, proposal_id))
        
        conn.commit()
        conn.close()
    
    def add_support_ticket(self, user_id, username, message):
        """Додавання звернення підтримки"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO support_tickets (user_id, username, message)
            VALUES (?, ?, ?)
        ''', (user_id, username, message))
        
        ticket_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return ticket_id
    
    def get_support_tickets(self, status='open'):
        """Отримання звернень підтримки"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM support_tickets WHERE status = ? ORDER BY created_at DESC
        ''', (status,))
        
        tickets = cursor.fetchall()
        conn.close()
        return tickets
    
    def update_ticket_status(self, ticket_id, status, admin_response=None):
        """Оновлення статусу звернення"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE support_tickets SET status = ?, admin_response = ?
            WHERE id = ?
        ''', (status, admin_response, ticket_id))
        
        conn.commit()
        conn.close() 