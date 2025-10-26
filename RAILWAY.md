# 🚂 Railway Deployment Guide

Complete step-by-step guide to deploy your Multi-Bot Telegram Reaction System on Railway.

## 📋 Prerequisites

Before you begin, make sure you have:
- ✅ A GitHub account
- ✅ A Telegram bot token from [@BotFather](https://t.me/BotFather)
- ✅ Additional bot tokens (5-15 bots recommended)
- ✅ A Railway account (sign up at [railway.app](https://railway.app))

---

## 🚀 Quick Deployment (5 Minutes)

### Step 1: Push Code to GitHub

1. Create a new repository on GitHub
2. Push this codebase to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Multi-Bot Telegram System"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

### Step 2: Create Railway Project

1. Go to [railway.app](https://railway.app)
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your repository
5. Railway will automatically detect Python and start building

### Step 3: Add PostgreSQL Database

1. In your Railway project dashboard, click **"New"**
2. Select **"Database"** → **"Add PostgreSQL"**
3. Railway will automatically:
   - Create a PostgreSQL database
   - Generate `DATABASE_URL` environment variable
   - Link it to your service

### Step 4: Set Environment Variables

1. Click on your service (the Python app, not the database)
2. Go to **"Variables"** tab
3. Click **"+ New Variable"** or use **"RAW Editor"**
4. Add your environment variables:

```bash
TELEGRAM_BOT_TOKEN=your_main_bot_token_from_botfather
```

**That's it!** Your `DATABASE_URL` is automatically provided by Railway's PostgreSQL service.

### Step 5: Deploy

Railway automatically deploys when you push to GitHub. Your bot will:
1. ✅ Run database migrations automatically
2. ✅ Create all necessary tables and indexes
3. ✅ Start the bot

---

## 🔧 Detailed Configuration

### Environment Variables Explained

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | ✅ Yes | Your main control bot token from BotFather | `123456789:ABCdefGHI...` |
| `DATABASE_URL` | ✅ Yes | PostgreSQL connection string (auto-provided by Railway) | `postgresql://user:pass@host:port/db` |

### Database Migration

The database migration happens **automatically** on every deployment via `migrate.py`.

The script creates:
- ✅ `bot_tokens` - Stores all bot tokens
- ✅ `channel_configs` - Per-channel settings
- ✅ `admin_settings` - System admin configuration
- ✅ `bot_stats` - Bot performance statistics
- ✅ `users` - Jaora Coin user accounts
- ✅ `transactions` - Coin transaction history
- ✅ All necessary indexes for performance
- ✅ Database views for analytics

**Manual Migration** (if needed):
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and link to your project
railway login
railway link

# Run migration manually
railway run python migrate.py
```

---

## 🔄 Continuous Deployment

Railway automatically redeploys when you push to GitHub:

```bash
# Make changes to your code
git add .
git commit -m "Update bot features"
git push

# Railway will automatically:
# 1. Detect the push
# 2. Run migrations
# 3. Deploy new version
# 4. Restart the bot
```

---

## 📊 Monitoring & Logs

### View Live Logs

1. Go to your Railway project
2. Click on your service
3. Go to **"Deployments"** tab
4. Click on the latest deployment
5. View real-time logs

### Common Log Messages

✅ **Successful Deployment:**
```
✅ Database migration completed successfully!
All tables, indexes, and views created.
Migration script completed. Starting bot...
ConfigManager initialized with PostgreSQL connection pool (5-20 connections)
Using PostgreSQL database with connection pool (5-20 connections)
Bot started successfully
```

❌ **Common Errors:**
```
DATABASE_URL environment variable not set!
→ Solution: Add PostgreSQL database to your project

PostgreSQL database is required but not available!
→ Solution: Make sure DATABASE_URL is set in environment variables
```

---

## 🛠️ Advanced Configuration

### Custom Start Command

If you want to modify how the bot starts, edit `railway.toml`:

```toml
[deploy]
startCommand = "python migrate.py && python main.py"
```

### Database Connection Pooling

The bot uses connection pooling for better performance:
- **Minimum connections**: 5
- **Maximum connections**: 20

This is configured in `config_manager.py` and `coin_manager.py`.

### Restart Policy

The bot is configured to restart on failure:
- **Policy**: `ON_FAILURE`
- **Max retries**: 10

This is set in `railway.toml`.

---

## 💰 Cost Estimation

Railway pricing (2025):
- **Hobby Plan**: $5/month minimum
- **Free credits**: $5/month with verified payment method
- **Pay-as-you-go**: Above free credits

**Estimated Monthly Cost for This Bot:**
- Small bot (1-2 channels): ~$5-8/month
- Medium bot (3-5 channels): ~$8-12/month
- Large bot (10+ channels): ~$12-20/month

Components:
- Python bot service: ~$3-10/month
- PostgreSQL database: ~$2-10/month
- (Based on CPU/memory usage)

---

## 🎯 Post-Deployment Setup

After your bot is deployed, complete the setup:

### 1. Start the Bot
Send `/start` to your bot on Telegram. You'll automatically become the admin.

### 2. Add Bot Tokens
```
/addbots
```
Then send your additional bot tokens one by one. Type `done` when finished.

### 3. Verify Bots
```
/verify
```
This will check all bots and remove any invalid tokens.

### 4. Configure Channels
```
/configure
```
Set up your channel with reaction pools and min/max reaction counts.

### 5. Add Bots to Channel
1. Go to your Telegram channel
2. Add all bots as administrators
3. Give them "Post Messages" permission

### 6. Test
Post something in your configured channel and watch the reactions! 🎉

---

## 🔍 Troubleshooting

### Bot Not Starting

**Check logs first:**
```bash
railway logs
```

**Common issues:**

1. **Missing `TELEGRAM_BOT_TOKEN`**
   - Go to Variables tab
   - Add your bot token

2. **Database connection failed**
   - Make sure PostgreSQL is added
   - Check if `DATABASE_URL` exists in variables

3. **Migration failed**
   - Check database logs
   - Try running migration manually:
     ```bash
     railway run python migrate.py
     ```

### Bot Not Responding to Commands

1. **Verify bot is running:**
   - Check deployment status in Railway
   - Look for "Bot started successfully" in logs

2. **Check bot token:**
   - Make sure token is correct
   - Try regenerating token from BotFather

3. **Restart deployment:**
   - Go to Deployments tab
   - Click "Redeploy" on latest deployment

### Reactions Not Sending

1. **Verify bots are added to channel:**
   ```
   /check_channel -1001234567890
   ```

2. **Check bot permissions:**
   - All bots must be admins
   - Must have "Post Messages" permission

3. **Verify channel is configured:**
   ```
   /status
   ```

### Database Issues

**Reset database (⚠️ WARNING: Deletes all data):**
```bash
# Via Railway CLI
railway link
railway run python

# In Python console:
import psycopg2
import os
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cursor = conn.cursor()
cursor.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
conn.commit()
exit()

# Then redeploy to run migrations
railway up
```

---

## 🔐 Security Best Practices

### Protect Your Bot Tokens

1. **Never commit tokens to GitHub:**
   - Use `.gitignore` to exclude sensitive files
   - Only store tokens in Railway environment variables

2. **Rotate tokens periodically:**
   - Generate new tokens from BotFather
   - Update in Railway variables
   - Remove old bots with `/verify`

3. **Use Railway's built-in secrets:**
   - All environment variables are encrypted
   - Never expose in logs or code

### Database Security

- ✅ Railway PostgreSQL uses SSL by default
- ✅ Connection pooling prevents connection exhaustion
- ✅ All queries use parameterized statements (SQL injection safe)

---

## 📈 Scaling Your Bot

### Horizontal Scaling (More Channels)

Simply add more channels via `/configure`. The bot handles multiple channels efficiently with:
- Connection pooling
- In-memory caching
- Indexed database queries

### Vertical Scaling (More Reactions)

1. Add more bot tokens via `/addbots`
2. Verify with `/verify`
3. Add new bots to your channels
4. Increase max_reactions in channel config

### Performance Optimization

The bot is already optimized with:
- ✅ Connection pooling (5-20 connections)
- ✅ Config caching (5 min TTL)
- ✅ Balance caching (60 sec TTL)
- ✅ Database indexes on all foreign keys
- ✅ Async operations for reactions

---

## 🔄 Database Backup & Restore

### Backup Database

```bash
# Install Railway CLI
railway login
railway link

# Get database credentials
railway variables

# Use pg_dump to backup
PGPASSWORD=<password> pg_dump -h <host> -p <port> -U <user> -d <database> > backup.sql
```

### Restore Database

```bash
# Restore from backup
PGPASSWORD=<password> psql -h <host> -p <port> -U <user> -d <database> < backup.sql
```

### Automated Backups

Railway Pro plan includes automated daily backups. For Hobby plan, consider using:
- GitHub Actions with pg_dump
- External backup services
- Railway cron jobs

---

## 📱 Monitoring & Analytics

### Built-in Database Views

The bot includes analytics views:

```sql
-- View all bot performance
SELECT * FROM bot_performance_view;

-- View user bot summaries
SELECT * FROM user_bot_summary;

-- View system overview
SELECT * FROM system_overview;
```

Access via Railway:
```bash
railway connect postgres
```

### Useful Queries

**Top performing bots:**
```sql
SELECT bot_username, total_reactions_sent, success_rate 
FROM bot_performance_view 
ORDER BY total_reactions_sent DESC 
LIMIT 10;
```

**User stats:**
```sql
SELECT username, balance, total_earned, total_spent, referral_count 
FROM users 
ORDER BY balance DESC 
LIMIT 10;
```

**System health:**
```sql
SELECT * FROM system_overview;
```

---

## 🆘 Getting Help

### Railway Support

- Documentation: [docs.railway.app](https://docs.railway.app)
- Discord: [discord.gg/railway](https://discord.gg/railway)
- GitHub: [github.com/railwayapp](https://github.com/railwayapp)

### Bot Commands

```
/help     - Complete command list
/status   - View your configuration
/verify   - Check bot health
```

---

## ✅ Deployment Checklist

Before going live, verify:

- [ ] GitHub repository created and code pushed
- [ ] Railway project created
- [ ] PostgreSQL database added
- [ ] `TELEGRAM_BOT_TOKEN` environment variable set
- [ ] Deployment successful (check logs)
- [ ] Database migration completed
- [ ] Bot responding to `/start` command
- [ ] Bot tokens added via `/addbots`
- [ ] Bots verified with `/verify`
- [ ] Channel configured with `/configure`
- [ ] All bots added as channel admins
- [ ] Test post shows reactions ✨

---

## 🎉 Success!

Your Multi-Bot Telegram Reaction System is now live on Railway!

**Next steps:**
1. Share your referral link to earn Jaora Coins
2. Configure more channels
3. Monitor bot performance with `/bot_stats`
4. Enjoy automatic reactions! 🎊

---

**Made with ❤️ for Telegram power users!**

Need help? Check logs or use `/help` in your bot.
