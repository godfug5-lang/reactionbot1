import sqlite3
import logging
import os
from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)

WELCOME_BONUS = 500
REFERRAL_BONUS = 100

try:
    import psycopg2  # type: ignore
    from psycopg2 import pool  # type: ignore
    from psycopg2.extras import RealDictCursor  # type: ignore
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False
    psycopg2 = None  # type: ignore
    pool = None  # type: ignore
    RealDictCursor = None  # type: ignore

@dataclass
class UserBalance:
    user_id: int
    username: str
    balance: int
    total_earned: int
    total_spent: int
    referral_count: int
    joined_date: str

@dataclass
class Transaction:
    id: int
    from_user: Optional[int]
    to_user: int
    amount: int
    tx_type: str
    description: str
    timestamp: str

class CoinManager:
    def __init__(self, db_file: str = "jaora_coins.db"):
        self.db_file = db_file
        self.use_postgres = POSTGRES_AVAILABLE and os.getenv('DATABASE_URL') is not None
        self.database_url = os.getenv('DATABASE_URL') if self.use_postgres else None
        
        if self.use_postgres:
            # Initialize connection pool for PostgreSQL
            self.connection_pool = pool.SimpleConnectionPool(  # type: ignore
                5,  # minconn
                20, # maxconn
                self.database_url,
                cursor_factory=RealDictCursor
            )
            logger.info("Using PostgreSQL database with connection pool (5-20 connections)")
        else:
            self.connection_pool = None
            logger.info("Using SQLite database")
        
        # In-memory cache for balance checks (reduces DB queries)
        self._balance_cache: Dict[int, tuple[int, float]] = {}  # user_id -> (balance, timestamp)
        self._cache_ttl: int = 60  # 60 seconds cache TTL
        
        self.initialize_database()
    
    def get_connection(self) -> Any:
        if self.use_postgres:
            return self.connection_pool.getconn()  # type: ignore
        else:
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            return conn
    
    def return_connection(self, conn: Any):
        """Return connection back to the pool or close SQLite connection"""
        if self.use_postgres:
            self.connection_pool.putconn(conn)  # type: ignore
        else:
            conn.close()
    
    def initialize_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_postgres:
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id BIGINT PRIMARY KEY,
                        username TEXT,
                        balance INTEGER DEFAULT 0,
                        total_earned INTEGER DEFAULT 0,
                        total_spent INTEGER DEFAULT 0,
                        referral_count INTEGER DEFAULT 0,
                        referred_by BIGINT,
                        joined_date TIMESTAMP NOT NULL
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS transactions (
                        id SERIAL PRIMARY KEY,
                        from_user BIGINT,
                        to_user BIGINT NOT NULL,
                        amount INTEGER NOT NULL,
                        tx_type TEXT NOT NULL,
                        description TEXT,
                        timestamp TIMESTAMP NOT NULL,
                        FOREIGN KEY (to_user) REFERENCES users (user_id)
                    )
                ''')
                
                # Create indexes for better query performance
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_from_user ON transactions(from_user)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_to_user ON transactions(to_user)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp DESC)
                ''')
            else:
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        balance INTEGER DEFAULT 0,
                        total_earned INTEGER DEFAULT 0,
                        total_spent INTEGER DEFAULT 0,
                        referral_count INTEGER DEFAULT 0,
                        referred_by INTEGER,
                        joined_date TEXT NOT NULL
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        from_user INTEGER,
                        to_user INTEGER NOT NULL,
                        amount INTEGER NOT NULL,
                        tx_type TEXT NOT NULL,
                        description TEXT,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (to_user) REFERENCES users (user_id)
                    )
                ''')
                
                # Create indexes for better query performance
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_from_user ON transactions(from_user)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_to_user ON transactions(to_user)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp DESC)
                ''')
            
            conn.commit()
            logger.info(f"Jaora Coin database initialized with indexes ({'PostgreSQL' if self.use_postgres else 'SQLite'})")
        finally:
            self.return_connection(conn)
    
    def user_exists(self, user_id: int) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        if self.use_postgres:
            cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
        else:
            cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        exists = cursor.fetchone() is not None
        self.return_connection(conn)
        return exists
    
    def add_user(self, user_id: int, username: Optional[str] = None, referred_by: Optional[int] = None) -> bool:
        if self.user_exists(user_id):
            return False
        
        if referred_by == user_id:
            logger.warning(f"User {user_id} attempted self-referral - ignoring")
            referred_by = None
        
        referrer_exists = False
        if referred_by:
            referrer_exists = self.user_exists(referred_by)
        
        logger.info(f"Adding new user: {user_id}, referred_by: {referred_by}, referrer_exists: {referrer_exists}")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            joined_date = datetime.now()
            if self.use_postgres:
                cursor.execute('''
                    INSERT INTO users (user_id, username, balance, total_earned, total_spent, referral_count, referred_by, joined_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ''', (user_id, username, WELCOME_BONUS, WELCOME_BONUS, 0, 0, referred_by, joined_date))
            else:
                cursor.execute('''
                    INSERT INTO users (user_id, username, balance, total_earned, total_spent, referral_count, referred_by, joined_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, username, WELCOME_BONUS, WELCOME_BONUS, 0, 0, referred_by, joined_date.isoformat()))
            
            self._add_transaction(
                cursor, 
                from_user=None, 
                to_user=user_id, 
                amount=WELCOME_BONUS, 
                tx_type='welcome_bonus',
                description='Welcome bonus'
            )
            
            if referred_by and referred_by != user_id and referrer_exists:
                logger.info(f"Processing referral bonus: referrer={referred_by}, referee={user_id}")
                
                if self.use_postgres:
                    cursor.execute(
                        "UPDATE users SET balance = balance + %s, total_earned = total_earned + %s, referral_count = referral_count + 1 WHERE user_id = %s",
                        (REFERRAL_BONUS, REFERRAL_BONUS, referred_by)
                    )
                else:
                    cursor.execute(
                        "UPDATE users SET balance = balance + ?, total_earned = total_earned + ?, referral_count = referral_count + 1 WHERE user_id = ?",
                        (REFERRAL_BONUS, REFERRAL_BONUS, referred_by)
                    )
                self._add_transaction(
                    cursor,
                    from_user=None,
                    to_user=referred_by,
                    amount=REFERRAL_BONUS,
                    tx_type='referral_bonus',
                    description=f'Referral bonus for inviting user {user_id}'
                )
                logger.info(f"Referrer {referred_by} received {REFERRAL_BONUS} coins")
                
                if self.use_postgres:
                    cursor.execute(
                        "UPDATE users SET balance = balance + %s, total_earned = total_earned + %s WHERE user_id = %s",
                        (REFERRAL_BONUS, REFERRAL_BONUS, user_id)
                    )
                else:
                    cursor.execute(
                        "UPDATE users SET balance = balance + ?, total_earned = total_earned + ? WHERE user_id = ?",
                        (REFERRAL_BONUS, REFERRAL_BONUS, user_id)
                    )
                self._add_transaction(
                    cursor,
                    from_user=None,
                    to_user=user_id,
                    amount=REFERRAL_BONUS,
                    tx_type='referral_bonus',
                    description=f'Referral bonus from user {referred_by}'
                )
                logger.info(f"Referee {user_id} received {REFERRAL_BONUS} coins")
            
            conn.commit()
            logger.info(f"New user added: {user_id}, referred by: {referred_by}")
            return True
        except Exception as e:
            conn.rollback()
            logger.error(f"Error adding user: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def _invalidate_balance_cache(self, user_id: int):
        """Invalidate cached balance for a user"""
        if user_id in self._balance_cache:
            del self._balance_cache[user_id]
    
    def get_balance(self, user_id: int) -> Optional[UserBalance]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.use_postgres:
            cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
        else:
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        self.return_connection(conn)
        
        if row:
            joined_date_str = row['joined_date']
            if isinstance(joined_date_str, str):
                pass
            else:
                joined_date_str = joined_date_str.isoformat() if hasattr(joined_date_str, 'isoformat') else str(joined_date_str)
            
            return UserBalance(
                user_id=row['user_id'],
                username=row['username'],
                balance=row['balance'],
                total_earned=row['total_earned'],
                total_spent=row['total_spent'],
                referral_count=row['referral_count'],
                joined_date=joined_date_str
            )
        return None
    
    def get_quick_balance(self, user_id: int) -> Optional[int]:
        """Quick balance check with caching - returns only balance amount"""
        import time
        current_time = time.time()
        
        # Check cache
        if user_id in self._balance_cache:
            cached_balance, cached_time = self._balance_cache[user_id]
            if (current_time - cached_time) < self._cache_ttl:
                return cached_balance
        
        # Cache miss or expired - fetch from DB
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_postgres:
                cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
            else:
                cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            
            if row:
                balance = row['balance']
                self._balance_cache[user_id] = (balance, current_time)
                return balance
            return None
        finally:
            self.return_connection(conn)
    
    def add_coins(self, user_id: int, amount: int, tx_type: str, description: str) -> bool:
        if not self.user_exists(user_id):
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_postgres:
                cursor.execute(
                    "UPDATE users SET balance = balance + %s, total_earned = total_earned + %s WHERE user_id = %s",
                    (amount, amount, user_id)
                )
            else:
                cursor.execute(
                    "UPDATE users SET balance = balance + ?, total_earned = total_earned + ? WHERE user_id = ?",
                    (amount, amount, user_id)
                )
            self._add_transaction(cursor, None, user_id, amount, tx_type, description)
            conn.commit()
            self._invalidate_balance_cache(user_id)  # Invalidate cache after update
            logger.info(f"Added {amount} coins to user {user_id}")
            return True
        except Exception as e:
            conn.rollback()
            logger.error(f"Error adding coins: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def deduct_coins(self, user_id: int, amount: int, tx_type: str, description: str) -> bool:
        # Use cached quick balance check for better performance
        quick_balance = self.get_quick_balance(user_id)
        if quick_balance is None or quick_balance < amount:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_postgres:
                cursor.execute(
                    "UPDATE users SET balance = balance - %s, total_spent = total_spent + %s WHERE user_id = %s AND balance >= %s",
                    (amount, amount, user_id, amount)
                )
            else:
                cursor.execute(
                    "UPDATE users SET balance = balance - ?, total_spent = total_spent + ? WHERE user_id = ? AND balance >= ?",
                    (amount, amount, user_id, amount)
                )
            
            if cursor.rowcount == 0:
                conn.rollback()
                self._invalidate_balance_cache(user_id)
                return False
            
            self._add_transaction(cursor, user_id, user_id, amount, tx_type, description)
            conn.commit()
            self._invalidate_balance_cache(user_id)  # Invalidate cache after update
            logger.info(f"Deducted {amount} coins from user {user_id}")
            return True
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deducting coins: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def transfer_coins(self, from_user_id: int, to_user_id: int, amount: int) -> tuple[bool, str]:
        if from_user_id == to_user_id:
            return False, "আপনি নিজেকে coin পাঠাতে পারবেন না!"
        
        if not self.user_exists(to_user_id):
            return False, "Recipient user এই bot ব্যবহার করেন না। তাকে প্রথমে /start করতে বলুন।"
        
        # Use cached quick balance check for better performance
        quick_balance = self.get_quick_balance(from_user_id)
        if quick_balance is None or quick_balance < amount:
            return False, f"অপর্যাপ্ত balance! আপনার কাছে {quick_balance if quick_balance else 0} coins আছে।"
        
        if amount <= 0:
            return False, "Amount অবশ্যই positive হতে হবে!"
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Atomic deduction with balance check to prevent race conditions
            if self.use_postgres:
                cursor.execute(
                    "UPDATE users SET balance = balance - %s, total_spent = total_spent + %s WHERE user_id = %s AND balance >= %s",
                    (amount, amount, from_user_id, amount)
                )
            else:
                cursor.execute(
                    "UPDATE users SET balance = balance - ?, total_spent = total_spent + ? WHERE user_id = ? AND balance >= ?",
                    (amount, amount, from_user_id, amount)
                )
            
            # Check if deduction was successful
            if cursor.rowcount == 0:
                conn.rollback()
                self._invalidate_balance_cache(from_user_id)
                return False, "Transfer failed: অপর্যাপ্ত balance (race condition prevented)"
            
            # Add to recipient
            if self.use_postgres:
                cursor.execute(
                    "UPDATE users SET balance = balance + %s, total_earned = total_earned + %s WHERE user_id = %s",
                    (amount, amount, to_user_id)
                )
            else:
                cursor.execute(
                    "UPDATE users SET balance = balance + ?, total_earned = total_earned + ? WHERE user_id = ?",
                    (amount, amount, to_user_id)
                )
            
            self._add_transaction(
                cursor, from_user_id, to_user_id, amount, 'transfer',
                f'Transfer from {from_user_id} to {to_user_id}'
            )
            
            conn.commit()
            # Invalidate both users' cache after transfer
            self._invalidate_balance_cache(from_user_id)
            self._invalidate_balance_cache(to_user_id)
            logger.info(f"Transferred {amount} coins from {from_user_id} to {to_user_id}")
            return True, "Transfer successful!"
        except Exception as e:
            conn.rollback()
            logger.error(f"Error transferring coins: {e}")
            return False, f"Transfer failed: {str(e)}"
        finally:
            self.return_connection(conn)
    
    def get_transactions(self, user_id: int, limit: int = 20) -> List[Transaction]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.use_postgres:
            cursor.execute('''
                SELECT * FROM transactions 
                WHERE from_user = %s OR to_user = %s
                ORDER BY id DESC
                LIMIT %s
            ''', (user_id, user_id, limit))
        else:
            cursor.execute('''
                SELECT * FROM transactions 
                WHERE from_user = ? OR to_user = ?
                ORDER BY id DESC
                LIMIT ?
            ''', (user_id, user_id, limit))
        
        rows = cursor.fetchall()
        self.return_connection(conn)
        
        transactions = []
        for row in rows:
            timestamp_str = row['timestamp']
            if isinstance(timestamp_str, str):
                pass
            else:
                timestamp_str = timestamp_str.isoformat() if hasattr(timestamp_str, 'isoformat') else str(timestamp_str)
            
            transactions.append(Transaction(
                id=row['id'],
                from_user=row['from_user'],
                to_user=row['to_user'],
                amount=row['amount'],
                tx_type=row['tx_type'],
                description=row['description'],
                timestamp=timestamp_str
            ))
        
        return transactions
    
    def _add_transaction(self, cursor, from_user: Optional[int], to_user: int, 
                        amount: int, tx_type: str, description: str):
        timestamp = datetime.now()
        if self.use_postgres:
            cursor.execute('''
                INSERT INTO transactions (from_user, to_user, amount, tx_type, description, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (from_user, to_user, amount, tx_type, description, timestamp))
        else:
            cursor.execute('''
                INSERT INTO transactions (from_user, to_user, amount, tx_type, description, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (from_user, to_user, amount, tx_type, description, timestamp.isoformat()))
    
    def update_username(self, user_id: int, username: str):
        if not self.user_exists(user_id):
            return
        
        conn = self.get_connection()
        cursor = conn.cursor()
        if self.use_postgres:
            cursor.execute("UPDATE users SET username = %s WHERE user_id = %s", (username, user_id))
        else:
            cursor.execute("UPDATE users SET username = ? WHERE user_id = ?", (username, user_id))
        conn.commit()
        self.return_connection(conn)
    
    def get_leaderboard(self, limit: int = 10) -> List[UserBalance]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.use_postgres:
            cursor.execute('''
                SELECT * FROM users 
                ORDER BY balance DESC 
                LIMIT %s
            ''', (limit,))
        else:
            cursor.execute('''
                SELECT * FROM users 
                ORDER BY balance DESC 
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        self.return_connection(conn)
        
        leaderboard = []
        for row in rows:
            joined_date_str = row['joined_date']
            if isinstance(joined_date_str, str):
                pass
            else:
                joined_date_str = joined_date_str.isoformat() if hasattr(joined_date_str, 'isoformat') else str(joined_date_str)
            
            leaderboard.append(UserBalance(
                user_id=row['user_id'],
                username=row['username'],
                balance=row['balance'],
                total_earned=row['total_earned'],
                total_spent=row['total_spent'],
                referral_count=row['referral_count'],
                joined_date=joined_date_str
            ))
        
        return leaderboard
