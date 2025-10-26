#!/usr/bin/env python3
"""
Database Migration Script for Railway Deployment
This script automatically creates all necessary database tables and indexes
"""
import os
import sys
import logging
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def run_migrations():
    """Run database migrations to create all necessary tables and indexes"""
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        logger.error("DATABASE_URL environment variable not set!")
        sys.exit(1)
    
    try:
        logger.info("Connecting to PostgreSQL database...")
        conn = psycopg2.connect(database_url)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        logger.info("Running database migrations...")
        
        # Create bot_tokens table
        logger.info("Creating bot_tokens table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bot_tokens (
                id SERIAL PRIMARY KEY,
                token TEXT UNIQUE NOT NULL,
                is_active BOOLEAN DEFAULT true,
                owner_user_id BIGINT,
                is_public BOOLEAN DEFAULT false,
                bot_username TEXT,
                bot_name TEXT,
                verification_status TEXT DEFAULT 'unverified',
                added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_verified TIMESTAMP
            )
        ''')
        
        # Create channel_configs table
        logger.info("Creating channel_configs table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS channel_configs (
                id SERIAL PRIMARY KEY,
                channel_id TEXT UNIQUE NOT NULL,
                reaction_pool TEXT[] NOT NULL,
                min_reactions INTEGER DEFAULT 1,
                max_reactions INTEGER DEFAULT 3,
                enabled BOOLEAN DEFAULT true,
                configured_by BIGINT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create admin_settings table
        logger.info("Creating admin_settings table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create bot_stats table
        logger.info("Creating bot_stats table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bot_stats (
                id SERIAL PRIMARY KEY,
                bot_token_id INTEGER UNIQUE REFERENCES bot_tokens(id) ON DELETE CASCADE,
                total_reactions_sent INTEGER DEFAULT 0,
                total_reactions_failed INTEGER DEFAULT 0,
                last_active TIMESTAMP,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create users table (for Jaora Coins)
        logger.info("Creating users table...")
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
        
        # Create transactions table (for Jaora Coins)
        logger.info("Creating transactions table...")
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
        
        # Create indexes for better performance
        logger.info("Creating database indexes...")
        
        # bot_tokens indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bot_tokens_owner ON bot_tokens(owner_user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bot_tokens_public ON bot_tokens(is_public) WHERE is_public = true')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bot_tokens_active ON bot_tokens(is_active) WHERE is_active = true')
        
        # channel_configs indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_channel_configs_user ON channel_configs(configured_by)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_channel_configs_enabled ON channel_configs(enabled) WHERE enabled = true')
        
        # transactions indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_from_user ON transactions(from_user)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_to_user ON transactions(to_user)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp DESC)')
        
        # Create views for analytics (optional but useful)
        logger.info("Creating database views...")
        
        cursor.execute('''
            CREATE OR REPLACE VIEW bot_performance_view AS
            SELECT 
                bt.id,
                bt.bot_username,
                bt.bot_name,
                bt.is_public,
                bt.owner_user_id,
                bt.verification_status,
                COALESCE(bs.total_reactions_sent, 0) as total_reactions_sent,
                COALESCE(bs.total_reactions_failed, 0) as total_reactions_failed,
                CASE 
                    WHEN COALESCE(bs.total_reactions_sent, 0) + COALESCE(bs.total_reactions_failed, 0) > 0
                    THEN ROUND(
                        COALESCE(bs.total_reactions_sent, 0)::numeric / 
                        (COALESCE(bs.total_reactions_sent, 0) + COALESCE(bs.total_reactions_failed, 0))::numeric * 100, 2
                    )
                    ELSE 0
                END as success_rate,
                bs.last_active,
                bt.added_date
            FROM bot_tokens bt
            LEFT JOIN bot_stats bs ON bt.id = bs.bot_token_id
            WHERE bt.is_active = true
            ORDER BY bs.total_reactions_sent DESC NULLS LAST
        ''')
        
        cursor.execute('''
            CREATE OR REPLACE VIEW user_bot_summary AS
            SELECT 
                owner_user_id,
                COUNT(*) as total_bots,
                SUM(CASE WHEN is_public THEN 1 ELSE 0 END) as public_bots,
                SUM(CASE WHEN NOT is_public THEN 1 ELSE 0 END) as private_bots,
                SUM(CASE WHEN verification_status = 'active' THEN 1 ELSE 0 END) as active_bots
            FROM bot_tokens
            WHERE is_active = true
            GROUP BY owner_user_id
        ''')
        
        cursor.execute('''
            CREATE OR REPLACE VIEW system_overview AS
            SELECT 
                (SELECT COUNT(*) FROM bot_tokens WHERE is_active = true) as total_active_bots,
                (SELECT COUNT(*) FROM bot_tokens WHERE is_active = true AND is_public = true) as total_public_bots,
                (SELECT COUNT(*) FROM channel_configs WHERE enabled = true) as total_active_channels,
                (SELECT COUNT(*) FROM users) as total_users,
                (SELECT SUM(balance) FROM users) as total_coins_in_circulation,
                (SELECT SUM(total_reactions_sent) FROM bot_stats) as total_reactions_sent
        ''')
        
        logger.info("✅ Database migration completed successfully!")
        logger.info("All tables, indexes, and views created.")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"❌ Database migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    logger.info("Starting database migration for Railway deployment...")
    run_migrations()
    logger.info("Migration script completed. Starting bot...")
