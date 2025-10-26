# Database Management Guide 📊

আপনার Multi-Bot Telegram Reaction System এখন সম্পূর্ণভাবে PostgreSQL database দিয়ে পরিচালিত হচ্ছে। এখানে সবকিছু database থেকে control করার জন্য comprehensive guide দেওয়া হলো।

## 📋 Database Tables

### 1. **users** - User Management
User information এবং Jaora Coin balance track করে।

```sql
SELECT * FROM users;
```

**Columns:**
- `user_id` - Telegram user ID (Primary Key)
- `username` - Telegram username
- `balance` - Current coin balance
- `total_earned` - Total coins earned
- `total_spent` - Total coins spent
- `referral_count` - Number of referrals
- `referred_by` - Referrer's user ID
- `joined_date` - Join date

**Useful Queries:**
```sql
-- Top 10 users by balance
SELECT user_id, username, balance FROM users ORDER BY balance DESC LIMIT 10;

-- Users with low balance
SELECT user_id, username, balance FROM users WHERE balance < 100;

-- Add coins to a user manually
UPDATE users SET balance = balance + 1000, total_earned = total_earned + 1000 
WHERE user_id = 7020461098;
```

### 2. **bot_tokens** - Bot Management
সব bot tokens এবং তাদের status track করে।

```sql
SELECT * FROM bot_tokens;
```

**Columns:**
- `id` - Auto-increment ID (Primary Key)
- `token` - Bot token (Unique)
- `bot_username` - Bot's username
- `bot_name` - Bot's display name
- `is_active` - Active/Inactive status
- `added_date` - When bot was added
- `last_verified` - Last verification time
- `verification_status` - Verification status

**Useful Queries:**
```sql
-- View all active bots
SELECT id, bot_username, bot_name, verification_status FROM bot_tokens WHERE is_active = true;

-- Add a new bot token
INSERT INTO bot_tokens (token, is_active, added_date) 
VALUES ('YOUR_BOT_TOKEN_HERE', true, CURRENT_TIMESTAMP);

-- Deactivate a bot
UPDATE bot_tokens SET is_active = false WHERE id = 1;

-- Delete a bot permanently
DELETE FROM bot_tokens WHERE id = 1;

-- Activate all bots
UPDATE bot_tokens SET is_active = true;
```

### 3. **channel_configs** - Channel Settings
প্রতিটি channel এর reaction configuration।

```sql
SELECT * FROM channel_configs;
```

**Columns:**
- `id` - Auto-increment ID (Primary Key)
- `channel_id` - Channel ID or username (Unique)
- `reaction_pool` - Array of available reactions
- `min_reactions` - Minimum reactions per post
- `max_reactions` - Maximum reactions per post
- `enabled` - Enabled/Disabled status
- `configured_by` - User ID who configured
- `created_date` - Creation date
- `updated_date` - Last update date

**Useful Queries:**
```sql
-- View all enabled channels
SELECT channel_id, min_reactions, max_reactions, 
       array_length(reaction_pool, 1) as reaction_count 
FROM channel_configs WHERE enabled = true;

-- Update reaction count for a channel
UPDATE channel_configs 
SET min_reactions = 5, max_reactions = 10 
WHERE channel_id = '-1002438866128';

-- Change reaction pool for a channel
UPDATE channel_configs 
SET reaction_pool = ARRAY['👍', '❤️', '🔥', '🎉', '😍', '💯'] 
WHERE channel_id = '-1002438866128';

-- Disable a channel
UPDATE channel_configs SET enabled = false WHERE channel_id = 'paidmet';

-- Enable all channels
UPDATE channel_configs SET enabled = true;

-- Delete a channel configuration
DELETE FROM channel_configs WHERE channel_id = 'paidmet';
```

### 4. **admin_settings** - Admin Configuration
System-wide admin settings।

```sql
SELECT * FROM admin_settings;
```

**Useful Queries:**
```sql
-- View current admin
SELECT setting_value FROM admin_settings WHERE setting_key = 'admin_user_id';

-- Change admin user
UPDATE admin_settings 
SET setting_value = '1234567890', updated_date = CURRENT_TIMESTAMP 
WHERE setting_key = 'admin_user_id';
```

### 5. **transactions** - Transaction History
সব coin transactions এর record।

```sql
SELECT * FROM transactions ORDER BY id DESC LIMIT 20;
```

**Columns:**
- `id` - Transaction ID (Primary Key)
- `from_user` - Sender user ID (NULL for system)
- `to_user` - Receiver user ID
- `amount` - Coin amount
- `tx_type` - Transaction type
- `description` - Transaction description
- `timestamp` - Transaction time

**Useful Queries:**
```sql
-- Recent transactions
SELECT * FROM transactions ORDER BY timestamp DESC LIMIT 20;

-- User's transaction history
SELECT * FROM transactions 
WHERE from_user = 7020461098 OR to_user = 7020461098 
ORDER BY timestamp DESC;

-- Total coins spent by type
SELECT tx_type, SUM(amount) as total 
FROM transactions 
GROUP BY tx_type;
```

### 6. **reaction_logs** - Reaction Activity Logs
সব reaction activity track করে (future use)।

```sql
SELECT * FROM reaction_logs ORDER BY timestamp DESC LIMIT 20;
```

**Columns:**
- `id` - Log ID (Primary Key)
- `channel_id` - Channel ID
- `message_id` - Message ID
- `user_id` - User who triggered
- `reactions_sent` - Number of reactions sent
- `reactions_failed` - Number of failed reactions
- `coins_spent` - Coins spent
- `reaction_mode` - 'auto' or 'manual'
- `timestamp` - Activity time

### 7. **bot_stats** - Bot Statistics
প্রতিটি bot এর performance stats (future use)।

```sql
SELECT * FROM bot_stats;
```

## 📊 Database Views (Ready-made Queries)

### 1. **system_stats** - Complete System Overview
পুরো system এর statistics একবারে দেখুন।

```sql
SELECT * FROM system_stats;
```

**Shows:**
- Active/Inactive bots count
- Enabled/Disabled channels count
- Total users
- Total coins in circulation
- Total coins spent
- Total transactions
- Total reactions sent

### 2. **bot_overview** - Bot Details
সব bots এর complete information।

```sql
SELECT * FROM bot_overview;
```

**Shows:**
- Bot username, name
- Active status
- Verification status
- Last verified time
- Total reactions sent/failed

### 3. **channel_overview** - Channel Details
সব channels এর complete information।

```sql
SELECT * FROM channel_overview;
```

**Shows:**
- Channel ID
- Reaction settings (min/max)
- Reaction pool size
- Enabled status
- Configured by (username)
- Total reactions sent

### 4. **user_summary** - User Analytics
প্রতিটি user এর complete statistics।

```sql
SELECT * FROM user_summary;
```

**Shows:**
- User ID, username
- Coin balance
- Total earned/spent
- Referral count
- Channels configured
- Total transactions
- Total reactions sent

## 🔧 Common Management Tasks

### User Management

**Give bonus coins to all users:**
```sql
UPDATE users SET balance = balance + 100, total_earned = total_earned + 100;
```

**Reset a user's balance:**
```sql
UPDATE users SET balance = 500, total_earned = 500, total_spent = 0 WHERE user_id = 7020461098;
```

**Find users by referrer:**
```sql
SELECT user_id, username, balance FROM users WHERE referred_by = 7020461098;
```

### Bot Management

**Check which bots need verification:**
```sql
SELECT id, bot_username, last_verified 
FROM bot_tokens 
WHERE last_verified IS NULL OR last_verified < CURRENT_TIMESTAMP - INTERVAL '7 days';
```

**Bulk activate/deactivate bots:**
```sql
-- Activate all
UPDATE bot_tokens SET is_active = true;

-- Deactivate all except first 3
UPDATE bot_tokens SET is_active = false WHERE id > 3;
```

### Channel Management

**Find channels without a configured user:**
```sql
SELECT channel_id FROM channel_configs WHERE configured_by IS NULL;
```

**Update all channels' min/max reactions:**
```sql
UPDATE channel_configs SET min_reactions = 5, max_reactions = 11;
```

**Add a popular reaction to all channels:**
```sql
UPDATE channel_configs 
SET reaction_pool = array_append(reaction_pool, '🎉') 
WHERE NOT ('🎉' = ANY(reaction_pool));
```

### Analytics Queries

**Daily transaction summary:**
```sql
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as total_transactions,
    SUM(amount) as total_coins_moved
FROM transactions
GROUP BY DATE(timestamp)
ORDER BY date DESC;
```

**Top spenders:**
```sql
SELECT user_id, username, total_spent 
FROM users 
ORDER BY total_spent DESC 
LIMIT 10;
```

**Top earners:**
```sql
SELECT user_id, username, total_earned 
FROM users 
ORDER BY total_earned DESC 
LIMIT 10;
```

**Referral leaderboard:**
```sql
SELECT user_id, username, referral_count, referral_count * 100 as coins_from_referrals
FROM users 
WHERE referral_count > 0
ORDER BY referral_count DESC;
```

## 🚀 Advanced Queries

### Find inactive users:
```sql
SELECT u.user_id, u.username, u.balance, u.joined_date
FROM users u
LEFT JOIN transactions t ON u.user_id = t.from_user OR u.user_id = t.to_user
WHERE t.id IS NULL AND u.joined_date < CURRENT_TIMESTAMP - INTERVAL '30 days';
```

### Channel performance:
```sql
SELECT 
    cc.channel_id,
    COUNT(rl.id) as total_reactions,
    SUM(rl.reactions_sent) as successful_reactions,
    SUM(rl.coins_spent) as total_coins_spent
FROM channel_configs cc
LEFT JOIN reaction_logs rl ON cc.channel_id = rl.channel_id
GROUP BY cc.channel_id
ORDER BY total_reactions DESC;
```

### Bot performance comparison:
```sql
SELECT 
    bt.bot_username,
    bs.total_reactions_sent,
    bs.total_reactions_failed,
    ROUND(100.0 * bs.total_reactions_sent / NULLIF(bs.total_reactions_sent + bs.total_reactions_failed, 0), 2) as success_rate
FROM bot_tokens bt
LEFT JOIN bot_stats bs ON bt.id = bs.bot_token_id
WHERE bt.is_active = true
ORDER BY success_rate DESC;
```

## 💡 Pro Tips

1. **Backup before major changes:**
   Database টি Replit automatically backup করে, তবে major changes এর আগে একবার verify করুন।

2. **Use transactions for bulk updates:**
   ```sql
   BEGIN;
   UPDATE users SET balance = balance + 100;
   UPDATE admin_settings SET setting_value = 'new_value' WHERE setting_key = 'some_key';
   COMMIT;
   ```

3. **Check system stats regularly:**
   ```sql
   SELECT * FROM system_stats;
   ```

4. **Monitor user balances:**
   ```sql
   SELECT COUNT(*) as low_balance_users FROM users WHERE balance < 50;
   ```

5. **Indexes are already created** for optimal performance on:
   - `bot_tokens.is_active`
   - `channel_configs.enabled`
   - `channel_configs.configured_by`
   - `reaction_logs.channel_id`
   - `reaction_logs.user_id`
   - `transactions.to_user`

## 🔐 Security Notes

- **Bot tokens** সরাসরি database এ stored আছে - এগুলো secure রাখুন
- Production database এ direct access সীমিত রাখুন
- Regular backups নিশ্চিত করুন
- Admin user ID পরিবর্তন করার সময় সাবধান থাকুন

## 📝 Database Schema Diagram

```
users (user management)
  ↓ configured_by
channel_configs (channel settings)
  
bot_tokens (bot management)
  ↓ bot_token_id
bot_stats (bot performance)

users → transactions (coin transfers)
users → reaction_logs (reaction activity)
channel_configs → reaction_logs
```

---

**সব কিছু এখন database থেকে control করতে পারবেন! 🎉**

Query চালাতে Replit এর Database tab ব্যবহার করুন অথবা SQL tools দিয়ে।
