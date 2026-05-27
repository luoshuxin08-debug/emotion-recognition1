#!/usr/bin/env python3
"""
数据库模块 - SQLite
"""

import os
import sqlite3
from datetime import datetime
from typing import Optional, Dict, List, Tuple
import threading
import contextlib

class Database:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'data', 'emotion_recognition.db')
        
        # 确保数据目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self._lock = threading.Lock()  # 添加线程锁
        self._init_tables()
    
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=30.0)
        # 设置事务设置
        conn.execute('PRAGMA busy_timeout = 30000')
        conn.execute('PRAGMA journal_mode = WAL')
        conn.execute('PRAGMA synchronous = NORMAL')
        return conn
    
    @contextlib.contextmanager
    def _get_cursor(self, commit=False):
        """获取游标上下文管理器，自动处理连接和锁"""
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                yield cursor
                if commit:
                    conn.commit()
            finally:
                conn.close()
    
    def _init_tables(self):
        """初始化数据库表"""
        with self._get_cursor(commit=True) as cursor:
            # 创建用户表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    email TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    avatar TEXT
                )
            ''')
            
            # 创建分析历史表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    filename TEXT NOT NULL,
                    emotion TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    result_type TEXT NOT NULL,
                    probabilities TEXT NOT NULL,
                    model_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # 创建每日心情表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS daily_mood (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    emotion TEXT NOT NULL,
                    confidence REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    UNIQUE(user_id, date)
                )
            ''')
    
    def create_user(self, username: str, password_hash: str, email: str = None) -> bool:
        """创建新用户"""
        try:
            with self._get_cursor(commit=True) as cursor:
                cursor.execute(
                    'INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)',
                    (username, password_hash, email)
                )
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """根据用户名获取用户"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None
    
    def update_last_login(self, user_id: int):
        """更新用户最后登录时间"""
        with self._get_cursor(commit=True) as cursor:
            cursor.execute(
                'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
                (user_id,)
            )

    def update_user_password(self, user_id: int, new_password_hash: str) -> bool:
        """更新用户密码"""
        try:
            with self._get_cursor(commit=True) as cursor:
                cursor.execute(
                    'UPDATE users SET password_hash = ? WHERE id = ?',
                    (new_password_hash, user_id)
                )
            return True
        except Exception:
            return False

    def update_username(self, user_id: int, new_username: str) -> bool:
        """更新用户名"""
        try:
            with self._get_cursor(commit=True) as cursor:
                cursor.execute(
                    'UPDATE users SET username = ? WHERE id = ?',
                    (new_username, user_id)
                )
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception:
            return False

    def update_user_avatar(self, user_id: int, avatar_path: str) -> bool:
        """更新用户头像"""
        try:
            with self._get_cursor(commit=True) as cursor:
                cursor.execute(
                    'UPDATE users SET avatar = ? WHERE id = ?',
                    (avatar_path, user_id)
                )
            return True
        except Exception:
            return False

    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """根据用户ID获取用户"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None
    
    def add_analysis_record(self, user_id: int, filename: str, emotion: str, 
                           confidence: float, result_type: str, 
                           probabilities: str, model_id: str) -> int:
        """添加分析记录"""
        with self._get_cursor(commit=True) as cursor:
            cursor.execute(
                'INSERT INTO analysis_history (user_id, filename, emotion, confidence, result_type, probabilities, model_id) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (user_id, filename, emotion, confidence, result_type, probabilities, model_id)
            )
            return cursor.lastrowid
    
    def get_user_history(self, user_id: int, limit: int = 50) -> List[Dict]:
        """获取用户的分析历史"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute(
                'SELECT * FROM analysis_history WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
                (user_id, limit)
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_analysis_records_between(self, user_id: int, start_date: str, end_date: str) -> List[Dict]:
        """获取指定日期范围内的分析记录"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute(
                '''
                SELECT * FROM analysis_history
                WHERE user_id = ?
                  AND datetime(created_at) >= datetime(?)
                  AND datetime(created_at) <= datetime(?)
                ORDER BY created_at ASC
                ''',
                (user_id, f'{start_date} 00:00:00', f'{end_date} 23:59:59')
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def delete_history_record(self, user_id: int, record_id: int) -> bool:
        """删除分析记录（用户只能删除自己的）"""
        with self._get_cursor(commit=True) as cursor:
            cursor.execute(
                'DELETE FROM analysis_history WHERE id = ? AND user_id = ?',
                (record_id, user_id)
            )
            return cursor.rowcount > 0
    
    def set_daily_mood(self, user_id: int, date: str, emotion: str, confidence: float = None) -> bool:
        """设置用户的每日心情（如果当天已有则覆盖）"""
        try:
            with self._get_cursor(commit=True) as cursor:
                cursor.execute('''
                    INSERT OR REPLACE INTO daily_mood (user_id, date, emotion, confidence)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, date, emotion, confidence))
            return True
        except Exception:
            return False
    
    def get_daily_mood(self, user_id: int, date: str) -> Optional[Dict]:
        """获取用户指定日期的心情"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute('''
                SELECT * FROM daily_mood WHERE user_id = ? AND date = ?
            ''', (user_id, date))
            row = cursor.fetchone()
            if row:
                return dict(row)
        return None

    def get_daily_mood_history(self, user_id: int, limit: int = 90) -> List[Dict]:
        """获取用户每日心情历史"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute('''
                SELECT * FROM daily_mood
                WHERE user_id = ?
                ORDER BY date DESC
                LIMIT ?
            ''', (user_id, limit))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_daily_moods_between(self, user_id: int, start_date: str, end_date: str) -> List[Dict]:
        """获取指定日期范围内的每日心情"""
        with self._get_cursor() as cursor:
            cursor.row_factory = sqlite3.Row
            cursor.execute('''
                SELECT * FROM daily_mood
                WHERE user_id = ?
                  AND date >= ?
                  AND date <= ?
                ORDER BY date ASC
            ''', (user_id, start_date, end_date))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

# 创建全局数据库实例
db = Database()
