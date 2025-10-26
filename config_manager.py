import os
import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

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

logger = logging.getLogger(__name__)

AVAILABLE_REACTIONS = [
    "👍", "👎", "❤️", "🔥", "🥰", "👏", "😁", "🤔", 
    "🤯", "😱", "🤬", "😢", "🎉", "🤩", "🤮", "💩",
    "🙏", "👌", "🕊️", "🤡", "🥱", "🥴", "😍", "🐳",
    "❤️‍🔥", "🌚", "🌭", "💯", "🤣", "⚡", "🍌", "🏆",
    "💔", "🤨", "😐", "🍓", "🍾", "💋", "🖕", "😈",
    "😴", "😭", "🤓", "👻", "👨‍💻", "👀", "🎃", "🙈",
    "😇", "😨", "🤝", "✍️", "🤗", "🫡", "🎅", "🎄",
    "☃️", "💅", "🤪", "🗿", "🆒", "💘", "🙉", "🦄",
    "😘", "💊", "🙊", "😎", "👾", "🤷‍♂️", "🤷"
]

@dataclass
class ChannelConfig:
    channel_id: str
    reaction_pool: List[str] = field(default_factory=lambda: ["👍", "❤️", "🔥"])
    min_reactions: int = 1
    max_reactions: int = 3
    enabled: bool = True
    configured_by: Optional[int] = None
    
    def get_random_count(self) -> int:
        import random
        return random.randint(self.min_reactions, self.max_reactions)

@dataclass
class BotConfig:
    tokens: List[str] = field(default_factory=list)
    channels: Dict[str, ChannelConfig] = field(default_factory=dict)
    admin_user_id: Optional[int] = None

class ConfigManager:
    def __init__(self):
        self.use_postgres = POSTGRES_AVAILABLE and os.getenv('DATABASE_URL') is not None
        self.database_url = os.getenv('DATABASE_URL') if self.use_postgres else None
        
        if not self.use_postgres:
            raise Exception("PostgreSQL database is required but not available!")
        
        # Initialize connection pool (5-20 connections)
        self.connection_pool = pool.SimpleConnectionPool(  # type: ignore
            5,  # minconn
            20, # maxconn
            self.database_url,
            cursor_factory=RealDictCursor
        )
        
        # Cache for config with TTL
        self._config_cache: Optional[BotConfig] = None
        self._config_cache_time: float = 0
        self._cache_ttl: int = 300  # 5 minutes cache TTL for better performance
        
        logger.info("ConfigManager initialized with PostgreSQL connection pool (5-20 connections)")
    
    def get_connection(self) -> Any:
        if self.use_postgres:
            return self.connection_pool.getconn()
        else:
            raise Exception("PostgreSQL not available!")
    
    def return_connection(self, conn: Any):
        """Return connection back to the pool"""
        if self.use_postgres:
            self.connection_pool.putconn(conn)
    
    def load_config(self, force_reload: bool = False) -> BotConfig:
        """Load config from database with caching"""
        # Check cache first
        current_time = time.time()
        if not force_reload and self._config_cache and (current_time - self._config_cache_time) < self._cache_ttl:
            return self._config_cache
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT token FROM bot_tokens WHERE is_active = true ORDER BY id")
            tokens = [row['token'] for row in cursor.fetchall()]
            
            cursor.execute("SELECT * FROM channel_configs WHERE enabled = true")
            channel_rows = cursor.fetchall()
            channels = {}
            for row in channel_rows:
                channels[row['channel_id']] = ChannelConfig(
                    channel_id=row['channel_id'],
                    reaction_pool=list(row['reaction_pool']),
                    min_reactions=row['min_reactions'],
                    max_reactions=row['max_reactions'],
                    enabled=row['enabled'],
                    configured_by=row['configured_by']
                )
            
            cursor.execute("SELECT setting_value FROM admin_settings WHERE setting_key = 'admin_user_id'")
            admin_row = cursor.fetchone()
            admin_user_id = int(admin_row['setting_value']) if admin_row and admin_row['setting_value'] else None
            
            config = BotConfig(
                tokens=tokens,
                channels=channels,
                admin_user_id=admin_user_id
            )
            
            # Update cache
            self._config_cache = config
            self._config_cache_time = current_time
            
            return config
        except Exception as e:
            logger.error(f"Error loading config from database: {e}")
            return BotConfig()
        finally:
            self.return_connection(conn)
    
    def invalidate_cache(self):
        """Invalidate config cache to force reload on next access"""
        self._config_cache = None
        self._config_cache_time = 0
    
    def add_bot_token(self, token: str, owner_user_id: Optional[int] = None, is_public: bool = False) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO bot_tokens (token, is_active, owner_user_id, is_public, added_date) 
                   VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP) 
                   ON CONFLICT (token) DO NOTHING""",
                (token, True, owner_user_id, is_public)
            )
            conn.commit()
            visibility = "public" if is_public else f"personal (user {owner_user_id})"
            logger.info(f"Added bot token ({visibility}): {token[:10]}...")
            self.invalidate_cache()  # Invalidate cache after adding bot
            return cursor.rowcount > 0
        except Exception as e:
            conn.rollback()
            logger.error(f"Error adding bot token: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def remove_bot_token(self, token: str) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM bot_tokens WHERE token = %s", (token,))
            conn.commit()
            logger.info(f"Removed bot token: {token[:10]}...")
            self.invalidate_cache()  # Invalidate cache after removing bot
            return cursor.rowcount > 0
        except Exception as e:
            conn.rollback()
            logger.error(f"Error removing bot token: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def update_bot_info(self, token: str, username: str, name: str, status: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """UPDATE bot_tokens 
                   SET bot_username = %s, bot_name = %s, 
                       verification_status = %s, last_verified = CURRENT_TIMESTAMP
                   WHERE token = %s""",
                (username, name, status, token)
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating bot info: {e}")
        finally:
            self.return_connection(conn)
    
    def get_bot_tokens(self, user_id: Optional[int] = None) -> List[str]:
        """Get bot tokens accessible to the user (their personal bots + public bots)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if user_id is None:
                cursor.execute("SELECT token FROM bot_tokens WHERE is_active = true ORDER BY id")
            else:
                cursor.execute(
                    """SELECT token FROM bot_tokens 
                       WHERE is_active = true 
                       AND (is_public = true OR owner_user_id = %s)
                       ORDER BY id""",
                    (user_id,)
                )
            tokens = [row['token'] for row in cursor.fetchall()]
            return tokens
        except Exception as e:
            logger.error(f"Error getting bot tokens: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def get_user_owned_bot_tokens(self, user_id: int) -> List[str]:
        """Get bot tokens owned by the user (personal + public bots where owner_user_id matches)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT token FROM bot_tokens 
                   WHERE is_active = true AND owner_user_id = %s
                   ORDER BY id""",
                (user_id,)
            )
            tokens = [row['token'] for row in cursor.fetchall()]
            return tokens
        except Exception as e:
            logger.error(f"Error getting user owned bot tokens: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def get_user_bots(self, user_id: int) -> dict:
        """Get separate lists of personal and public bots for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT id, bot_username, bot_name, token, is_public, owner_user_id, verification_status
                   FROM bot_tokens 
                   WHERE is_active = true AND owner_user_id = %s
                   ORDER BY id""",
                (user_id,)
            )
            personal_bots = cursor.fetchall()
            
            cursor.execute(
                """SELECT id, bot_username, bot_name, token, is_public, owner_user_id, verification_status
                   FROM bot_tokens 
                   WHERE is_active = true AND is_public = true
                   ORDER BY id"""
            )
            public_bots = cursor.fetchall()
            
            return {
                'personal': [dict(bot) for bot in personal_bots],
                'public': [dict(bot) for bot in public_bots]
            }
        except Exception as e:
            logger.error(f"Error getting user bots: {e}")
            return {'personal': [], 'public': []}
        finally:
            self.return_connection(conn)
    
    def set_channel_config(self, channel_id: str, config: ChannelConfig):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO channel_configs 
                   (channel_id, reaction_pool, min_reactions, max_reactions, enabled, configured_by, created_date, updated_date)
                   VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                   ON CONFLICT (channel_id) DO UPDATE SET
                       reaction_pool = EXCLUDED.reaction_pool,
                       min_reactions = EXCLUDED.min_reactions,
                       max_reactions = EXCLUDED.max_reactions,
                       enabled = EXCLUDED.enabled,
                       configured_by = EXCLUDED.configured_by,
                       updated_date = CURRENT_TIMESTAMP""",
                (config.channel_id, config.reaction_pool, config.min_reactions, 
                 config.max_reactions, config.enabled, config.configured_by)
            )
            conn.commit()
            logger.info(f"Saved channel config for: {channel_id}")
            self.invalidate_cache()  # Invalidate cache after channel config change
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving channel config: {e}")
        finally:
            self.return_connection(conn)
    
    def get_channel_config(self, channel_id: str) -> Optional[ChannelConfig]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM channel_configs WHERE channel_id = %s", (str(channel_id),))
            row = cursor.fetchone()
            
            if row:
                return ChannelConfig(
                    channel_id=row['channel_id'],
                    reaction_pool=list(row['reaction_pool']),
                    min_reactions=row['min_reactions'],
                    max_reactions=row['max_reactions'],
                    enabled=row['enabled'],
                    configured_by=row['configured_by']
                )
            return None
        except Exception as e:
            logger.error(f"Error getting channel config: {e}")
            return None
        finally:
            self.return_connection(conn)
    
    def set_admin_user(self, user_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO admin_settings (setting_key, setting_value, updated_date)
                   VALUES ('admin_user_id', %s, CURRENT_TIMESTAMP)
                   ON CONFLICT (setting_key) DO UPDATE SET
                       setting_value = EXCLUDED.setting_value,
                       updated_date = CURRENT_TIMESTAMP""",
                (str(user_id),)
            )
            conn.commit()
            logger.info(f"Set admin user: {user_id}")
            self.invalidate_cache()  # Invalidate cache after admin change
        except Exception as e:
            conn.rollback()
            logger.error(f"Error setting admin user: {e}")
        finally:
            self.return_connection(conn)
    
    def is_admin(self, user_id: int) -> bool:
        config = self.load_config()
        return config.admin_user_id == user_id
    
    def get_user_channels(self, user_id: int) -> Dict[str, ChannelConfig]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT * FROM channel_configs WHERE configured_by = %s",
                (user_id,)
            )
            rows = cursor.fetchall()
            
            channels = {}
            for row in rows:
                channels[row['channel_id']] = ChannelConfig(
                    channel_id=row['channel_id'],
                    reaction_pool=list(row['reaction_pool']),
                    min_reactions=row['min_reactions'],
                    max_reactions=row['max_reactions'],
                    enabled=row['enabled'],
                    configured_by=row['configured_by']
                )
            
            return channels
        except Exception as e:
            logger.error(f"Error getting user channels: {e}")
            return {}
        finally:
            self.return_connection(conn)
    
    def get_all_channels(self) -> Dict[str, ChannelConfig]:
        config = self.load_config()
        return config.channels
    
    def update_bot_stats(self, token: str, reactions_sent: int, reactions_failed: int):
        """Update bot statistics after sending reactions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get bot_token_id
            cursor.execute("SELECT id FROM bot_tokens WHERE token = %s", (token,))
            result = cursor.fetchone()
            if not result:
                return
            
            bot_token_id = result['id']
            
            # Insert or update bot_stats
            cursor.execute("""
                INSERT INTO bot_stats (bot_token_id, total_reactions_sent, total_reactions_failed, last_active, created_date, updated_date)
                VALUES (%s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                ON CONFLICT (bot_token_id) DO UPDATE SET
                    total_reactions_sent = bot_stats.total_reactions_sent + EXCLUDED.total_reactions_sent,
                    total_reactions_failed = bot_stats.total_reactions_failed + EXCLUDED.total_reactions_failed,
                    last_active = CURRENT_TIMESTAMP,
                    updated_date = CURRENT_TIMESTAMP
            """, (bot_token_id, reactions_sent, reactions_failed))
            
            conn.commit()
            logger.info(f"Updated stats for bot {bot_token_id}: +{reactions_sent} sent, +{reactions_failed} failed")
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating bot stats: {e}")
        finally:
            self.return_connection(conn)
    
    def get_bot_stats(self, token: str) -> Optional[Dict]:
        """Get statistics for a specific bot"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT bs.*, bt.bot_username, bt.bot_name
                FROM bot_stats bs
                JOIN bot_tokens bt ON bs.bot_token_id = bt.id
                WHERE bt.token = %s
            """, (token,))
            result = cursor.fetchone()
            
            if result:
                total_reactions = result['total_reactions_sent'] + result['total_reactions_failed']
                success_rate = (result['total_reactions_sent'] / total_reactions * 100) if total_reactions > 0 else 0
                
                return {
                    'bot_token_id': result['bot_token_id'],
                    'bot_username': result['bot_username'],
                    'bot_name': result['bot_name'],
                    'total_reactions_sent': result['total_reactions_sent'],
                    'total_reactions_failed': result['total_reactions_failed'],
                    'success_rate': round(success_rate, 2),
                    'last_active': result['last_active'],
                    'created_date': result.get('created_date'),
                    'updated_date': result.get('updated_date')
                }
            return None
        except Exception as e:
            logger.error(f"Error getting bot stats: {e}")
            return None
        finally:
            self.return_connection(conn)
    
    def get_all_bot_stats(self, user_id: Optional[int] = None) -> List[Dict]:
        """Get statistics for all bots, optionally filtered by user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if user_id:
                cursor.execute("""
                    SELECT bs.*, bt.bot_username, bt.bot_name, bt.is_public, bt.owner_user_id
                    FROM bot_tokens bt
                    LEFT JOIN bot_stats bs ON bt.id = bs.bot_token_id
                    WHERE bt.is_active = true AND (bt.is_public = true OR bt.owner_user_id = %s)
                    ORDER BY bs.total_reactions_sent DESC NULLS LAST
                """, (user_id,))
            else:
                cursor.execute("""
                    SELECT bs.*, bt.bot_username, bt.bot_name, bt.is_public, bt.owner_user_id
                    FROM bot_tokens bt
                    LEFT JOIN bot_stats bs ON bt.id = bs.bot_token_id
                    WHERE bt.is_active = true
                    ORDER BY bs.total_reactions_sent DESC NULLS LAST
                """)
            
            results = cursor.fetchall()
            stats_list = []
            
            for result in results:
                total_sent = result['total_reactions_sent'] or 0
                total_failed = result['total_reactions_failed'] or 0
                total_reactions = total_sent + total_failed
                success_rate = (total_sent / total_reactions * 100) if total_reactions > 0 else 0
                
                stats_list.append({
                    'bot_token_id': result.get('bot_token_id'),
                    'bot_username': result['bot_username'] or 'Unknown',
                    'bot_name': result['bot_name'] or 'Unknown',
                    'is_public': result['is_public'],
                    'owner_user_id': result['owner_user_id'],
                    'total_reactions_sent': total_sent,
                    'total_reactions_failed': total_failed,
                    'success_rate': round(success_rate, 2),
                    'last_active': result.get('last_active'),
                    'created_date': result.get('created_date'),
                    'updated_date': result.get('updated_date')
                })
            
            return stats_list
        except Exception as e:
            logger.error(f"Error getting all bot stats: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def get_public_bots_info(self) -> List[Dict]:
        """Get information about all public bots"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT bt.id, bt.bot_username, bt.bot_name, bt.added_date, bt.owner_user_id,
                       bt.verification_status, bt.last_verified,
                       COALESCE(bs.total_reactions_sent, 0) as total_reactions_sent,
                       COALESCE(bs.total_reactions_failed, 0) as total_reactions_failed,
                       bs.last_active
                FROM bot_tokens bt
                LEFT JOIN bot_stats bs ON bt.id = bs.bot_token_id
                WHERE bt.is_active = true AND bt.is_public = true
                ORDER BY bs.total_reactions_sent DESC NULLS LAST, bt.added_date DESC
            """)
            
            results = cursor.fetchall()
            bots_info = []
            
            for result in results:
                total_sent = result['total_reactions_sent']
                total_failed = result['total_reactions_failed']
                total_reactions = total_sent + total_failed
                success_rate = (total_sent / total_reactions * 100) if total_reactions > 0 else 0
                
                bots_info.append({
                    'id': result['id'],
                    'bot_username': result['bot_username'] or 'Unknown',
                    'bot_name': result['bot_name'] or 'Unknown',
                    'added_date': result['added_date'],
                    'owner_user_id': result['owner_user_id'],
                    'verification_status': result['verification_status'] or 'unverified',
                    'last_verified': result['last_verified'],
                    'total_reactions_sent': total_sent,
                    'total_reactions_failed': total_failed,
                    'success_rate': round(success_rate, 2),
                    'last_active': result['last_active']
                })
            
            return bots_info
        except Exception as e:
            logger.error(f"Error getting public bots info: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def toggle_bot_visibility(self, token: str, make_public: bool) -> bool:
        """Toggle bot visibility between public and personal"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE bot_tokens SET is_public = %s WHERE token = %s",
                (make_public, token)
            )
            conn.commit()
            action = "public" if make_public else "personal"
            logger.info(f"Bot visibility changed to {action}: {token[:10]}...")
            return cursor.rowcount > 0
        except Exception as e:
            conn.rollback()
            logger.error(f"Error toggling bot visibility: {e}")
            return False
        finally:
            self.return_connection(conn)
    
    def transfer_bot_ownership(self, token: str, new_owner_user_id: int) -> bool:
        """Transfer bot ownership to another user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE bot_tokens SET owner_user_id = %s WHERE token = %s",
                (new_owner_user_id, token)
            )
            conn.commit()
            logger.info(f"Bot ownership transferred to user {new_owner_user_id}: {token[:10]}...")
            return cursor.rowcount > 0
        except Exception as e:
            conn.rollback()
            logger.error(f"Error transferring bot ownership: {e}")
            return False
        finally:
            self.return_connection(conn)
