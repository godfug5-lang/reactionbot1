import os
import logging
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)
from config_manager import ConfigManager, ChannelConfig, AVAILABLE_REACTIONS
from bot_manager import MultiBotManager
from coin_manager import CoinManager

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

config_manager = ConfigManager()
bot_manager = MultiBotManager(config_manager)
coin_manager = CoinManager()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    username = update.message.from_user.username or update.message.from_user.first_name
    
    referred_by = None
    if context.args and len(context.args) > 0:
        try:
            referred_by = int(context.args[0])
        except ValueError:
            pass
    
    is_new_user = not coin_manager.user_exists(user_id)
    if is_new_user:
        coin_manager.add_user(user_id, username, referred_by)
        coin_bonus_msg = "\n\n🪙 **Welcome Bonus!**\nআপনি 500 Jaora Coins পেয়েছেন!"
        if referred_by:
            coin_bonus_msg += f"\n✨ Referral Bonus: আপনি এবং আপনার referrer উভয়ে 100 করে extra coins পেয়েছেন!"
    else:
        coin_manager.update_username(user_id, username)
        coin_bonus_msg = ""
    
    config = config_manager.load_config()
    if not config.admin_user_id:
        config_manager.set_admin_user(user_id)
        admin_msg = "\n✨ আপনি এখন admin হিসেবে set হয়ে গেছেন!"
    else:
        admin_msg = ""
    
    balance = coin_manager.get_balance(user_id)
    bot_count = bot_manager.get_bot_count()
    
    welcome_message = f"""
🤖 Welcome to Multi-Bot Reaction System!

**Current Status:**
- Active Bots: {bot_count}
- Your User ID: `{user_id}`
- 🪙 Jaora Coins: **{balance.balance if balance else 0}**{admin_msg}{coin_bonus_msg}

**🎯 Key Features:**
- একাধিক bot দিয়ে একসাথে multiple reactions পাঠান
- প্রতিটা channel/group এর জন্য আলাদা settings
- Random reaction count (যেমন: 5-11টা)
- Jaora Coin economy (1 coin = 1 reaction)
- Manual & Automatic উভয় mode এ coins ব্যয় হয়

**📝 Bot Management:**
/addbots - Bot tokens add করুন (Public/Personal)
/bot_list - আপনার bots দেখুন (stats সহ)
/bot_stats - Bot performance statistics
/verify - আপনার bots verify করুন (auto cleanup)
/verify_public - সব public bots verify করুন (Admin only)

**🌍 Public Bot Features:**
/public_bots - Available public bots discover করুন
/make_public - আপনার bot public করুন
/make_private - Bot private করুন
/bot_transfer - Bot ownership transfer করুন

**⚙️ Channel Setup:**
/configure - Channel settings configure করুন
/get_channel_id - Channel ID বের করুন
/check_channel - Bot membership verify করুন

**🪙 Coin Commands:**
/balance - আপনার coin balance দেখুন
/transfer - অন্যকে coins পাঠান
/transactions - Transaction history দেখুন
/referral - Referral link পান (100 coins/referral)

/help - সম্পূর্ণ help guide দেখুন

**🚀 Quick Start:**
1. `/addbots` দিয়ে bot tokens add করুন
2. `/configure` দিয়ে channel settings করুন
3. Reactions পাঠান এবং coins ব্যয় করুন! 🎉
    """
    await update.message.reply_text(welcome_message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    help_text = """
📖 **Multi-Bot Reaction System - Help Guide**

**🤖 Bot Management:**
• `/addbots` - Bot tokens add করুন (Public/Personal) (Admin only)
• `/bot_list` - আপনার bots দেখুন (stats সহ)
• `/bot_stats` - Detailed bot performance statistics
• `/verify` - আপনার bots verify করুন + auto cleanup
• `/verify_public` - সব public bots verify করুন (Admin only)
• `/add_guide` - Step-by-step setup guide

**🌍 Public Bot Discovery:**
• `/public_bots` - সব available public bots দেখুন
• `/make_public <bot_id>` - আপনার bot public করুন
• `/make_private <bot_id>` - Bot কে private করুন
• `/bot_transfer <bot_id> <user_id>` - Bot ownership transfer

**🆔 Channel Setup (Admin Only):**
• `/get_channel_id` - Channel ID খুঁজে বের করুন
• `/configure` - Channel settings configure করুন
• `/check_channel <id>` - Bot membership check করুন
• `/status` - সব configuration দেখুন

**🪙 Jaora Coin System:**
• `/balance` - আপনার coin balance দেখুন
• `/referral` - Referral link generate করুন (100 coins/referral)
• `/transfer <user_id> <amount>` - অন্যকে coins পাঠান
• `/transactions` - আপনার transaction history

**💰 Earning Coins:**
• Welcome Bonus: 500 coins (first time `/start`)
• Referral Bonus: 100 coins (you + friend both)
• Transfer: অন্যদের কাছ থেকে receive করুন

**💸 Using Coins:**
• 1 Jaora Coin = 1 Reaction
• Post link পাঠান → Coins deduct হবে → Reactions যাবে
• Balance check করুন: `/balance`

**🔒 Bot Visibility:**
• **Personal Bots:** শুধু আপনি use করতে পারবেন
• **Public Bots:** সবাই use করতে পারবে
• Change anytime: `/make_public` or `/make_private`
• Transfer to others: `/bot_transfer`

**📊 Bot Statistics:**
• Track reactions sent/failed
• View success rates
• Monitor bot performance
• Use `/bot_stats` for detailed analytics

**🔄 Automatic Mode (Coin Required):**
- আপনি চ্যানেল configure করলে
- Bot গুলো channel এ admin বানান (required)
- "Post Messages" permission দিন
- নতুন post এ automatically reaction পাঠাবে
- আপনার balance থেকে coins deduct হবে (1 coin = 1 reaction)

**✍️ Manual Mode (Coin Required):**
- Post link পাঠান: https://t.me/channel/123
- Balance check হবে automatically
- Coins deduct করে reaction পাঠাবে
- 1 coin = 1 reaction

**💡 Pro Tips:**
- বেশি bot = বেশি reactions সম্ভব
- Referral link share করে unlimited coins earn করুন
- Public bots share করে community help করুন
- `/bot_stats` দিয়ে regularly monitor করুন
- Low balance হলে `/referral` use করুন

**🆘 Need Help?**
Use `/add_guide` for detailed setup instructions!
    """
    await update.message.reply_text(help_text)

async def addbots_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    if not config_manager.is_admin(user_id):
        await update.message.reply_text("❌ শুধুমাত্র admin এই command ব্যবহার করতে পারবেন!")
        return
    
    if context.user_data is not None:
        context.user_data['adding_bots'] = True
        context.user_data['temp_tokens'] = []
    
    await update.message.reply_text(
        "🤖 **Bot Tokens Add করুন**\n\n"
        "একটার পর একটা bot token পাঠান।\n"
        "শেষ হলে 'done' বা 'finish' লিখুন।\n"
        "Cancel করতে 'cancel' লিখুন।\n\n"
        "Example token format:\n"
        "`1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`"
    )

async def configure_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    if not config_manager.is_admin(user_id):
        await update.message.reply_text("❌ শুধুমাত্র admin এই command ব্যবহার করতে পারবেন!")
        return
    
    if context.user_data is not None:
        context.user_data['configuring_channel'] = True
        context.user_data['config_step'] = 'channel_id'
    
    await update.message.reply_text(
        "⚙️ **Channel Configuration**\n\n"
        "Channel ID বা username পাঠান:\n"
        "- Channel ID: `-1001234567890`\n"
        "- Username: `@channel_name`\n"
        "- অথবা 'cancel' লিখে cancel করুন"
    )

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    bot_count = bot_manager.get_bot_count()
    
    status_msg = f"📊 **Your Status**\n\n"
    status_msg += f"**Active Bots:** {bot_count}\n\n"
    
    user_channels = config_manager.get_user_channels(user_id)
    
    status_msg += f"**Your Configured Channels:** {len(user_channels)}\n\n"
    
    if user_channels:
        for channel_id, channel_config in user_channels.items():
            status_msg += f"📺 Channel: `{channel_id}`\n"
            status_msg += f"   Reactions: {channel_config.min_reactions}-{channel_config.max_reactions}\n"
            status_msg += f"   Pool: {', '.join(channel_config.reaction_pool[:5])}"
            if len(channel_config.reaction_pool) > 5:
                status_msg += f" (+{len(channel_config.reaction_pool) - 5} more)"
            status_msg += f"\n   Status: {'✅ Enabled' if channel_config.enabled else '❌ Disabled'}\n\n"
    else:
        status_msg += "⚠️ আপনার কোনো channel configured নেই!\n"
        status_msg += "Use `/configure` to configure a channel.\n"
    
    await update.message.reply_text(status_msg)

async def verify_bots_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    status_msg = await update.message.reply_text(
        "🔍 Verifying your bots and cleaning up...\n"
        "এটাতে কিছু সময় লাগতে পারে।"
    )
    
    result = await bot_manager.verify_and_cleanup_bots(user_id)
    
    msg = "🤖 **Your Bot Verification & Cleanup Results:**\n\n"
    
    if result['valid']:
        msg += f"✅ **Active Bots ({len(result['valid'])}):**\n"
        for bot in result['valid']:
            msg += f"{bot['index']}. @{bot['username']} - {bot['name']}\n"
        msg += "\n"
    
    if result['invalid']:
        msg += f"🗑️ **Removed Invalid Bots ({result['removed_count']}):**\n"
        for bot in result['invalid']:
            msg += f"❌ Bot #{bot['index']} - {bot['status']}\n"
        msg += "\n"
        msg += "✨ Invalid bots automatically removed!\n\n"
    
    msg += f"📊 **Summary:**\n"
    msg += f"• Active: {result['remaining_count']} bots\n"
    msg += f"• Removed: {result['removed_count']} bots\n"
    
    if result['remaining_count'] == 0:
        msg += "\n⚠️ No active bots remaining!\n"
        msg += "Use `/addbots` to add new bot tokens."
    else:
        msg += "\n✅ Your bots are verified and ready to use!\n"
        msg += "Use `/bot_list` to see all details."
    
    await status_msg.edit_text(msg)

async def verify_public_bots_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    if user_id != 7020461098:
        await update.message.reply_text("❌ শুধুমাত্র admin এই command ব্যবহার করতে পারবেন!")
        return
    
    status_msg = await update.message.reply_text(
        "🔍 Verifying all public bots and cleaning up...\n"
        "এটাতে কিছু সময় লাগতে পারে।"
    )
    
    result = await bot_manager.verify_and_cleanup_public_bots()
    
    msg = "🤖 **Public Bot Verification & Cleanup Results:**\n\n"
    
    if result['valid']:
        msg += f"✅ **Active Public Bots ({len(result['valid'])}):**\n"
        for bot in result['valid']:
            msg += f"{bot['index']}. @{bot['username']} - {bot['name']}\n"
        msg += "\n"
    
    if result['invalid']:
        msg += f"🗑️ **Removed Invalid Bots ({result['removed_count']}):**\n"
        for bot in result['invalid']:
            msg += f"❌ Bot #{bot['index']} - {bot['status']}\n"
        msg += "\n"
        msg += "✨ Invalid bots automatically removed!\n\n"
    
    msg += f"📊 **Summary:**\n"
    msg += f"• Active: {result['remaining_count']} public bots\n"
    msg += f"• Removed: {result['removed_count']} bots\n"
    
    if result['remaining_count'] == 0:
        msg += "\n⚠️ No public bots remaining!"
    else:
        msg += "\n✅ All public bots are verified and ready!"
    
    await status_msg.edit_text(msg)

async def get_channel_id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    help_text = """
🆔 **Channel ID কিভাবে বের করবেন?**

**Method 1: Message Forward করে (সহজ):**
1. আপনার channel থেকে যেকোনো একটা message forward করুন
2. এই bot এ forward করুন
3. Bot automatically channel ID দেখাবে!

**Method 2: Manual (যদি bot channel এ admin না হয়):**
1. আপনার channel এ যান
2. যেকোনো post এর উপর click করুন
3. Post link copy করুন (যেমন: t.me/channel_name/123)
4. Bot এ link টা পাঠান
5. Bot channel ID দেখাবে!

**Method 3: Web Telegram:**
1. Web Telegram খুলুন (web.telegram.org)
2. আপনার channel খুলুন
3. URL দেখুন: web.telegram.org/z/#-1001234567890
4. `-1001234567890` এটাই আপনার channel ID!

**এখন চেষ্টা করুন:**
- Channel থেকে একটা message forward করুন এখানে! 👇
    """
    
    await update.message.reply_text(help_text)

async def bot_list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    user_bots_count = bot_manager.get_bot_count(user_id)
    if user_bots_count == 0:
        await update.message.reply_text(
            "❌ কোনো bot configured নেই!\n"
            "প্রথমে `/addbots` command ব্যবহার করুন।"
        )
        return
    
    await update.message.reply_text("🔍 Getting bot information with stats...")
    
    # Get bot stats
    stats_list = config_manager.get_all_bot_stats(user_id)
    stats_by_id = {s['bot_token_id']: s for s in stats_list if s['bot_token_id']}
    
    bots_data = config_manager.get_user_bots(user_id)
    personal_bots = bots_data['personal']
    public_bots = bots_data['public']
    
    msg = f"🤖 **Your Bot List & Stats**\n\n"
    msg += f"**Total Accessible Bots:** {user_bots_count}\n\n"
    
    if personal_bots:
        msg += f"🔒 **Your Personal Bots ({len(personal_bots)}):**\n"
        for i, bot in enumerate(personal_bots, 1):
            bot_id = bot.get('id')
            username = bot.get('bot_username') or 'Unknown'
            name = bot.get('bot_name') or 'Unknown'
            status = bot.get('verification_status') or 'unverified'
            
            # Get stats for this bot
            stats = stats_by_id.get(bot_id)
            
            status_emoji = "✅" if status == "active" else "⚠️"
            
            if username != 'Unknown':
                msg += f"{i}. {status_emoji} `@{username}`\n"
                msg += f"   Name: {name}\n"
                
                if stats:
                    sent = stats['total_reactions_sent']
                    failed = stats['total_reactions_failed']
                    success_rate = stats['success_rate']
                    msg += f"   📊 {sent} reactions ({success_rate}% success)\n"
                else:
                    msg += f"   📊 New bot (no stats yet)\n"
            else:
                msg += f"{i}. Bot #{bot_id} (not verified yet)\n"
            msg += "\n"
    
    if public_bots:
        msg += f"🌍 **Public Bots ({len(public_bots)}):**\n"
        for i, bot in enumerate(public_bots, 1):
            bot_id = bot.get('id')
            username = bot.get('bot_username') or 'Unknown'
            name = bot.get('bot_name') or 'Unknown'
            status = bot.get('verification_status') or 'unverified'
            
            # Get stats for this bot
            stats = stats_by_id.get(bot_id)
            
            status_emoji = "✅" if status == "active" else "⚠️"
            
            if username != 'Unknown':
                msg += f"{i}. {status_emoji} `@{username}`\n"
                msg += f"   Name: {name}\n"
                
                if stats:
                    sent = stats['total_reactions_sent']
                    success_rate = stats['success_rate']
                    msg += f"   📊 {sent} reactions ({success_rate}% success)\n"
                else:
                    msg += f"   📊 New bot (no stats yet)\n"
            else:
                msg += f"{i}. Bot #{bot_id} (not verified yet)\n"
            msg += "\n"
    
    msg += "💡 **Usage:**\n"
    msg += "1. Tap each username to copy\n"
    msg += "2. Go to your channel → Administrators → Add Administrator\n"
    msg += "3. Paste and search for the bot\n"
    msg += "4. Add as admin with 'Post Messages' permission\n\n"
    msg += "🔒 Personal = শুধু আপনি | 🌍 Public = সবাই\n"
    msg += "View detailed stats: `/bot_stats`"
    
    await update.message.reply_text(msg)

async def add_guide_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    guide_text = """
📚 **Bot Setup Guide - Step by Step**

**🎯 Goal:** Add all bots as admins to your channel/group

**📝 Steps:**

**1️⃣ Get Bot Usernames:**
   Use `/bot_list` command to see all your bot usernames

**2️⃣ Open Your Channel:**
   Go to your Telegram channel/group

**3️⃣ Access Admin Settings:**
   • Desktop: Click channel name → Administrators
   • Mobile: Tap channel name → Edit → Administrators

**4️⃣ Add Each Bot:**
   • Click "Add Administrator"
   • Search for bot username (e.g., @YourBot)
   • Select the bot

**5️⃣ Set Permissions:**
   ✅ Enable: **Post Messages** (required)
   ✅ Optional: Other permissions as needed
   ❌ Disable: Add New Admins (recommended)

**6️⃣ Verify Setup:**
   Use `/check_channel <channel_id>` to verify all bots are added

**⚡ Quick Tips:**
• You only need to do this once per channel
• All bots need "Post Messages" permission for reactions
• Use `/get_channel_id` to find your channel ID
• After adding, automatic reactions will work!

**🔍 Check Status:**
`/check_channel -1001234567890` (replace with your ID)

Need help? Use `/help` for more commands!
    """
    
    await update.message.reply_text(guide_text)

async def check_channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    if not config_manager.is_admin(user_id):
        await update.message.reply_text("❌ শুধুমাত্র admin এই command ব্যবহার করতে পারবেন!")
        return
    
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ **Channel ID দিন!**\n\n"
            "Usage: `/check_channel -1001234567890`\n\n"
            "Channel ID জানেন না? `/get_channel_id` use করুন।"
        )
        return
    
    try:
        channel_id = int(context.args[0])
    except ValueError:
        channel_username = context.args[0].replace('@', '')
        try:
            chat = await context.bot.get_chat(f"@{channel_username}")
            channel_id = chat.id
        except Exception as e:
            await update.message.reply_text(
                f"❌ Invalid channel ID/username!\n\n"
                f"Error: {str(e)}\n\n"
                f"Use: `/check_channel -1001234567890`\n"
                f"Or: `/check_channel @channel_username`"
            )
            return
    
    status_msg = await update.message.reply_text(
        "🔍 Checking bot membership...\n"
        "এটাতে কিছু সময় লাগতে পারে।"
    )
    
    try:
        result = await bot_manager.check_channel_membership(channel_id)
        
        msg = f"📊 **Channel Membership Status**\n\n"
        msg += f"📺 Channel ID: `{channel_id}`\n"
        msg += f"🤖 Total Bots: {result['total_bots']}\n"
        msg += f"✅ Members: {result['member_count']}\n"
        msg += f"❌ Non-Members: {len(result['non_members'])}\n\n"
        
        if result['members']:
            msg += "**✅ Bots in Channel:**\n"
            for bot in result['members']:
                admin_badge = "👑" if bot['is_admin'] else "👤"
                msg += f"{admin_badge} {bot['username']} - {bot['name']}\n"
                msg += f"   Status: {bot['status']}\n"
            msg += "\n"
        
        if result['non_members']:
            msg += "**❌ Bots NOT in Channel:**\n"
            for bot in result['non_members']:
                msg += f"• {bot['username']} - {bot['name']}\n"
            msg += "\n**⚠️ Action Required:**\n"
            msg += "এই bot গুলো channel এ admin বানান!\n"
            msg += "Guide দেখতে `/add_guide` use করুন।\n"
        else:
            msg += "🎉 **All bots are members!**\n"
            msg += "Automatic reactions should work perfectly!\n"
        
        await status_msg.edit_text(msg)
        logger.info(f"Channel membership check complete: {channel_id}")
        
    except Exception as e:
        await status_msg.edit_text(
            f"❌ **Error!**\n\n"
            f"Error: {str(e)}\n\n"
            f"নিশ্চিত করুন:\n"
            f"1. Channel ID সঠিক\n"
            f"2. Bot গুলোর access আছে\n"
            f"3. Channel টি exist করে"
        )
        logger.error(f"Error checking channel membership: {e}")

async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    if not coin_manager.user_exists(user_id):
        await update.message.reply_text(
            "❌ আপনি এখনো register করেননি!\n"
            "প্রথমে `/start` command ব্যবহার করুন।"
        )
        return
    
    balance = coin_manager.get_balance(user_id)
    if not balance:
        await update.message.reply_text("❌ Error retrieving balance!")
        return
    
    msg = f"""
🪙 **Your Jaora Coin Wallet**

💰 **Current Balance:** {balance.balance} coins

📊 **Statistics:**
• Total Earned: {balance.total_earned} coins
• Total Spent: {balance.total_spent} coins
• Referrals: {balance.referral_count} users

👥 **Earn More Coins:**
• Share your referral link: `/referral`
• Each successful referral = 100 coins!

📅 Member since: {balance.joined_date[:10]}
    """
    
    await update.message.reply_text(msg)

async def referral_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    if not coin_manager.user_exists(user_id):
        await update.message.reply_text(
            "❌ আপনি এখনো register করেননি!\n"
            "প্রথমে `/start` command ব্যবহার করুন।"
        )
        return
    
    bot_username = context.bot.username
    referral_link = f"https://t.me/{bot_username}?start={user_id}"
    
    balance = coin_manager.get_balance(user_id)
    if not balance:
        await update.message.reply_text("❌ Error retrieving balance!")
        return
    
    msg = f"""
👥 **Your Referral Program**

🔗 **Your Referral Link:**
`{referral_link}`

💰 **Rewards:**
• You earn: 100 Jaora Coins per referral
• Your friend earns: 100 Jaora Coins (+ 500 welcome bonus)

📊 **Your Stats:**
• Total Referrals: {balance.referral_count}
• Earned from Referrals: {balance.referral_count * 100} coins

💡 **How it works:**
1. Share your referral link with friends
2. When they click and /start the bot
3. Both of you get 100 coins instantly!

**শেয়ার করুন এবং coins জিতুন!** 🎉
    """
    
    await update.message.reply_text(msg)

async def transfer_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    if not coin_manager.user_exists(user_id):
        await update.message.reply_text(
            "❌ আপনি এখনো register করেননি!\n"
            "প্রথমে `/start` command ব্যবহার করুন।"
        )
        return
    
    if not context.args or len(context.args) < 2:
        balance = coin_manager.get_balance(user_id)
        balance_amount = balance.balance if balance else 0
        await update.message.reply_text(
            f"💸 **Coin Transfer**\n\n"
            f"Your Balance: {balance_amount} coins\n\n"
            f"**Usage:**\n"
            f"`/transfer <user_id> <amount>`\n\n"
            f"**Example:**\n"
            f"`/transfer 123456789 50`\n\n"
            f"এতে user_id 123456789 কে 50 coins পাঠাবে।"
        )
        return
    
    try:
        to_user_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid format!\n\n"
            "Usage: `/transfer <user_id> <amount>`\n"
            "Example: `/transfer 123456789 50`"
        )
        return
    
    success, message = coin_manager.transfer_coins(user_id, to_user_id, amount)
    
    if success:
        from_balance = coin_manager.get_balance(user_id)
        balance_amount = from_balance.balance if from_balance else 0
        await update.message.reply_text(
            f"✅ **Transfer Successful!**\n\n"
            f"💸 Sent: {amount} coins\n"
            f"👤 To User: `{to_user_id}`\n"
            f"💰 Your Balance: {balance_amount} coins"
        )
        
        try:
            await context.bot.send_message(
                chat_id=to_user_id,
                text=f"💰 **Coins Received!**\n\n"
                     f"আপনি {amount} Jaora Coins পেয়েছেন\n"
                     f"From User: `{user_id}`\n\n"
                     f"Check your balance: /balance"
            )
        except Exception as e:
            logger.warning(f"Could not notify recipient: {e}")
    else:
        await update.message.reply_text(f"❌ **Transfer Failed!**\n\n{message}")

async def transactions_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    if not coin_manager.user_exists(user_id):
        await update.message.reply_text(
            "❌ আপনি এখনো register করেননি!\n"
            "প্রথমে `/start` command ব্যবহার করুন।"
        )
        return
    
    transactions = coin_manager.get_transactions(user_id, limit=15)
    
    if not transactions:
        await update.message.reply_text(
            "📜 **Transaction History**\n\n"
            "কোনো transaction নেই।"
        )
        return
    
    msg = "📜 **Transaction History**\n\n"
    
    for tx in transactions:
        date = tx.timestamp[:10]
        time = tx.timestamp[11:16]
        
        if tx.tx_type == 'welcome_bonus':
            emoji = "🎁"
            detail = "Welcome Bonus"
        elif tx.tx_type == 'referral_bonus':
            emoji = "👥"
            detail = "Referral Bonus"
        elif tx.tx_type == 'transfer':
            if tx.from_user == user_id:
                emoji = "💸"
                detail = f"Sent to {tx.to_user}"
            else:
                emoji = "💰"
                detail = f"Received from {tx.from_user}"
        elif tx.tx_type == 'reaction':
            emoji = "❤️"
            detail = "Reaction sent"
        else:
            emoji = "📝"
            detail = tx.tx_type
        
        sign = "+" if (tx.from_user is None or tx.from_user != user_id) else "-"
        msg += f"{emoji} {sign}{tx.amount} coins - {detail}\n"
        msg += f"   {date} {time}\n\n"
    
    msg += f"Use `/balance` to see your current balance."
    
    await update.message.reply_text(msg)

async def public_bots_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    public_bots = config_manager.get_public_bots_info()
    
    if not public_bots:
        await update.message.reply_text(
            "🌍 **Public Bots**\n\n"
            "কোনো public bot available নেই!\n\n"
            "Public bots হলো এমন bots যা সবাই use করতে পারে।\n"
            "আপনি চাইলে আপনার bots public করতে পারেন `/make_public` দিয়ে।"
        )
        return
    
    msg = f"🌍 **Available Public Bots ({len(public_bots)}):**\n\n"
    msg += "এই bots সবাই use করতে পারবে:\n\n"
    
    for i, bot in enumerate(public_bots, 1):
        username = bot['bot_username']
        name = bot['bot_name']
        reactions_sent = bot['total_reactions_sent']
        success_rate = bot['success_rate']
        status = bot['verification_status']
        
        status_emoji = "✅" if status == "active" else "⚠️"
        
        msg += f"{i}. {status_emoji} `{username}`\n"
        msg += f"   Name: {name}\n"
        if reactions_sent > 0:
            msg += f"   📊 Stats: {reactions_sent} reactions ({success_rate}% success)\n"
        else:
            msg += f"   📊 Stats: New bot (not used yet)\n"
        msg += "\n"
    
    msg += "**💡 কিভাবে use করবেন:**\n"
    msg += "1. Bot username copy করুন\n"
    msg += "2. আপনার channel এ bot add করুন (admin বানান)\n"
    msg += "3. Channel configure করুন `/configure`\n"
    msg += "4. Reactions পাঠান!\n\n"
    msg += "**🔒 Own Bot:**\n"
    msg += "আপনার নিজের bot add করতে `/addbots` ব্যবহার করুন।"
    
    await update.message.reply_text(msg)

async def bot_stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    stats_list = config_manager.get_all_bot_stats(user_id)
    
    if not stats_list:
        await update.message.reply_text(
            "📊 **Bot Statistics**\n\n"
            "কোনো bot stats পাওয়া যায়নি!\n"
            "প্রথমে `/addbots` দিয়ে bots add করুন।"
        )
        return
    
    msg = f"📊 **Bot Performance Statistics**\n\n"
    msg += f"**Total Bots:** {len(stats_list)}\n\n"
    
    for i, stats in enumerate(stats_list, 1):
        username = stats['bot_username']
        name = stats['bot_name']
        sent = stats['total_reactions_sent']
        failed = stats['total_reactions_failed']
        success_rate = stats['success_rate']
        is_public = stats['is_public']
        last_active = stats['last_active']
        
        visibility = "🌍 Public" if is_public else "🔒 Personal"
        
        msg += f"{i}. `{username}` {visibility}\n"
        msg += f"   Name: {name}\n"
        msg += f"   ✅ Sent: {sent} reactions\n"
        msg += f"   ❌ Failed: {failed} reactions\n"
        msg += f"   📈 Success Rate: {success_rate}%\n"
        
        if last_active:
            last_active_str = str(last_active)[:19]
            msg += f"   🕐 Last Active: {last_active_str}\n"
        else:
            msg += f"   🕐 Last Active: Never\n"
        
        msg += "\n"
    
    total_sent = sum(s['total_reactions_sent'] for s in stats_list)
    total_failed = sum(s['total_reactions_failed'] for s in stats_list)
    overall_success = (total_sent / (total_sent + total_failed) * 100) if (total_sent + total_failed) > 0 else 0
    
    msg += f"**📈 Overall Statistics:**\n"
    msg += f"• Total Reactions Sent: {total_sent}\n"
    msg += f"• Total Failed: {total_failed}\n"
    msg += f"• Overall Success Rate: {round(overall_success, 2)}%"
    
    await update.message.reply_text(msg)

async def make_public_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    bots_data = config_manager.get_user_bots(user_id)
    personal_bots = bots_data['personal']
    
    if not personal_bots:
        await update.message.reply_text(
            "🔒 **Make Bot Public**\n\n"
            "আপনার কোনো personal bot নেই যা public করা যাবে!\n\n"
            "প্রথমে `/addbots` দিয়ে personal bots add করুন।"
        )
        return
    
    msg = "🌍 **Make Bot Public**\n\n"
    msg += "কোন bot টি public করতে চান?\n\n"
    msg += "**Your Personal Bots:**\n\n"
    
    for i, bot in enumerate(personal_bots, 1):
        username = bot.get('bot_username') or 'Unknown'
        name = bot.get('bot_name') or 'Unknown'
        bot_id = bot.get('id')
        msg += f"{i}. `{username}` - {name}\n"
        msg += f"   ID: `{bot_id}`\n\n"
    
    msg += "**Usage:**\n"
    msg += "`/make_public <bot_id>`\n\n"
    msg += "**Example:**\n"
    msg += "`/make_public 5`\n\n"
    msg += "**Note:** Public bot হলে সবাই use করতে পারবে।"
    
    if context.args and len(context.args) > 0:
        try:
            bot_id = int(context.args[0])
            
            # Find the bot token by ID
            bot_found = None
            for bot in personal_bots:
                if bot.get('id') == bot_id:
                    bot_found = bot
                    break
            
            if not bot_found:
                await update.message.reply_text(
                    f"❌ Bot ID `{bot_id}` আপনার personal bots এ পাওয়া যায়নি!\n"
                    "Use `/make_public` to see your bot list."
                )
                return
            
            token = bot_found.get('token')
            username = bot_found.get('bot_username') or 'Unknown'
            
            success = config_manager.toggle_bot_visibility(token, make_public=True)
            
            if success:
                bot_manager.reload_bots()
                await update.message.reply_text(
                    f"✅ **Bot Now Public!**\n\n"
                    f"Bot: `{username}`\n"
                    f"ID: `{bot_id}`\n\n"
                    f"🌍 এই bot এখন public - সবাই use করতে পারবে!\n"
                    f"এটি `/public_bots` list এ দেখা যাবে।\n\n"
                    f"Private করতে চাইলে `/make_private {bot_id}` ব্যবহার করুন।"
                )
            else:
                await update.message.reply_text("❌ Bot visibility update করতে পারিনি!")
            return
        except ValueError:
            pass
    
    await update.message.reply_text(msg)

async def make_private_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    bots_data = config_manager.get_user_bots(user_id)
    personal_bots = bots_data['personal']
    
    if not personal_bots:
        await update.message.reply_text(
            "🔒 **Make Bot Private**\n\n"
            "আপনার কোনো bot নেই!\n\n"
            "প্রথমে `/addbots` দিয়ে bots add করুন।"
        )
        return
    
    public_bots = [bot for bot in personal_bots if bot.get('is_public')]
    
    if not public_bots:
        await update.message.reply_text(
            "🔒 **Make Bot Private**\n\n"
            "আপনার কোনো public bot নেই যা private করা যাবে!\n\n"
            "সব bots already private আছে। ✅"
        )
        return
    
    msg = "🔒 **Make Bot Private**\n\n"
    msg += "কোন bot টি private করতে চান?\n\n"
    msg += "**Your Public Bots:**\n\n"
    
    for i, bot in enumerate(public_bots, 1):
        username = bot.get('bot_username') or 'Unknown'
        name = bot.get('bot_name') or 'Unknown'
        bot_id = bot.get('id')
        msg += f"{i}. `{username}` - {name}\n"
        msg += f"   ID: `{bot_id}`\n\n"
    
    msg += "**Usage:**\n"
    msg += "`/make_private <bot_id>`\n\n"
    msg += "**Example:**\n"
    msg += "`/make_private 5`\n\n"
    msg += "**Note:** Private bot হলে শুধু আপনি use করতে পারবেন।"
    
    if context.args and len(context.args) > 0:
        try:
            bot_id = int(context.args[0])
            
            # Find the bot token by ID
            bot_found = None
            for bot in public_bots:
                if bot.get('id') == bot_id:
                    bot_found = bot
                    break
            
            if not bot_found:
                await update.message.reply_text(
                    f"❌ Bot ID `{bot_id}` আপনার public bots এ পাওয়া যায়নি!\n"
                    "Use `/make_private` to see your bot list."
                )
                return
            
            token = bot_found.get('token')
            username = bot_found.get('bot_username') or 'Unknown'
            
            success = config_manager.toggle_bot_visibility(token, make_public=False)
            
            if success:
                bot_manager.reload_bots()
                await update.message.reply_text(
                    f"✅ **Bot Now Private!**\n\n"
                    f"Bot: `{username}`\n"
                    f"ID: `{bot_id}`\n\n"
                    f"🔒 এই bot এখন private - শুধু আপনি use করতে পারবেন!\n"
                    f"এটি `/public_bots` list থেকে remove হয়ে গেছে।\n\n"
                    f"Public করতে চাইলে `/make_public {bot_id}` ব্যবহার করুন।"
                )
            else:
                await update.message.reply_text("❌ Bot visibility update করতে পারিনি!")
            return
        except ValueError:
            pass
    
    await update.message.reply_text(msg)

async def bot_transfer_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    
    bots_data = config_manager.get_user_bots(user_id)
    personal_bots = bots_data['personal']
    
    if not personal_bots:
        await update.message.reply_text(
            "💸 **Transfer Bot Ownership**\n\n"
            "আপনার কোনো bot নেই যা transfer করা যাবে!\n\n"
            "প্রথমে `/addbots` দিয়ে bots add করুন।"
        )
        return
    
    if not context.args or len(context.args) < 2:
        msg = "💸 **Transfer Bot Ownership**\n\n"
        msg += "অন্য user কে bot ownership transfer করুন।\n\n"
        msg += "**Your Bots:**\n\n"
        
        for i, bot in enumerate(personal_bots, 1):
            username = bot.get('bot_username') or 'Unknown'
            name = bot.get('bot_name') or 'Unknown'
            bot_id = bot.get('id')
            msg += f"{i}. `{username}` - {name}\n"
            msg += f"   ID: `{bot_id}`\n\n"
        
        msg += "**Usage:**\n"
        msg += "`/bot_transfer <bot_id> <new_owner_user_id>`\n\n"
        msg += "**Example:**\n"
        msg += "`/bot_transfer 5 123456789`\n\n"
        msg += "**⚠️ Warning:**\n"
        msg += "Transfer করার পর আপনি এই bot access করতে পারবেন না!\n"
        msg += "New owner সম্পূর্ণ control পাবে।"
        
        await update.message.reply_text(msg)
        return
    
    try:
        bot_id = int(context.args[0])
        new_owner_id = int(context.args[1])
        
        if new_owner_id == user_id:
            await update.message.reply_text("❌ আপনি নিজেকে bot transfer করতে পারবেন না!")
            return
        
        # Find the bot
        bot_found = None
        for bot in personal_bots:
            if bot.get('id') == bot_id:
                bot_found = bot
                break
        
        if not bot_found:
            await update.message.reply_text(
                f"❌ Bot ID `{bot_id}` আপনার bots এ পাওয়া যায়নি!\n"
                "Use `/bot_transfer` to see your bot list."
            )
            return
        
        # Check if new owner exists
        if not coin_manager.user_exists(new_owner_id):
            await update.message.reply_text(
                f"❌ User ID `{new_owner_id}` এই bot ব্যবহার করেন না!\n"
                f"তাকে প্রথমে `/start` করতে বলুন।"
            )
            return
        
        token = bot_found.get('token')
        username = bot_found.get('bot_username') or 'Unknown'
        
        success = config_manager.transfer_bot_ownership(token, new_owner_id)
        
        if success:
            bot_manager.reload_bots()
            await update.message.reply_text(
                f"✅ **Bot Ownership Transferred!**\n\n"
                f"Bot: `{username}`\n"
                f"ID: `{bot_id}`\n"
                f"New Owner: `{new_owner_id}`\n\n"
                f"💸 Bot successfully transferred!\n"
                f"New owner এখন full control পাবে।"
            )
            
            # Notify new owner
            try:
                await context.bot.send_message(
                    chat_id=new_owner_id,
                    text=f"🎁 **Bot Ownership Received!**\n\n"
                         f"You received a bot from user `{user_id}`!\n\n"
                         f"Bot: `{username}`\n"
                         f"ID: `{bot_id}`\n\n"
                         f"Check your bots: /bot_list\n"
                         f"View stats: /bot_stats"
                )
            except Exception as e:
                logger.warning(f"Could not notify new owner: {e}")
        else:
            await update.message.reply_text("❌ Bot ownership transfer করতে পারিনি!")
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid format!\n\n"
            "Usage: `/bot_transfer <bot_id> <new_owner_user_id>`\n"
            "Example: `/bot_transfer 5 123456789`"
        )

async def handle_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.channel_post:
        return
    
    channel_id = update.channel_post.chat_id
    message_id = update.channel_post.message_id
    
    channel_config = config_manager.get_channel_config(str(channel_id))
    
    if not channel_config or not channel_config.enabled:
        logger.info(f"Channel {channel_id} not configured or disabled")
        return
    
    if not channel_config.configured_by:
        logger.warning(f"Channel {channel_id} has no configured_by user - skipping coin deduction")
        return
    
    user_id = channel_config.configured_by
    
    estimated_reactions = min(
        channel_config.get_random_count(),
        bot_manager.get_bot_count(user_id),
        len(channel_config.reaction_pool)
    )
    
    balance = coin_manager.get_balance(user_id)
    if not balance or balance.balance < estimated_reactions:
        logger.warning(f"User {user_id} has insufficient balance for automatic reactions in channel {channel_id}")
        return
    
    try:
        success, fail = await bot_manager.send_reactions_to_post(
            channel_id, message_id, channel_config, user_id=user_id
        )
        
        if success > 0:
            coin_manager.deduct_coins(
                user_id,
                success,
                'reaction',
                f'Auto reaction to channel {channel_id} message {message_id}'
            )
            logger.info(f"Deducted {success} coins from user {user_id} for automatic reactions")
        
        logger.info(
            f"Automatic reactions sent to channel {channel_id}: "
            f"{success} success, {fail} failed"
        )
    except Exception as e:
        logger.error(f"Error in automatic channel reaction: {e}")

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    
    chat_id = update.message.chat_id
    message_id = update.message.message_id
    
    channel_config = config_manager.get_channel_config(str(chat_id))
    
    if not channel_config or not channel_config.enabled:
        return
    
    if not channel_config.configured_by:
        logger.warning(f"Group {chat_id} has no configured_by user - skipping coin deduction")
        return
    
    user_id = channel_config.configured_by
    
    estimated_reactions = min(
        channel_config.get_random_count(),
        bot_manager.get_bot_count(user_id),
        len(channel_config.reaction_pool)
    )
    
    balance = coin_manager.get_balance(user_id)
    if not balance or balance.balance < estimated_reactions:
        logger.warning(f"User {user_id} has insufficient balance for automatic reactions in group {chat_id}")
        return
    
    try:
        success, fail = await bot_manager.send_reactions_to_post(
            chat_id, message_id, channel_config, user_id=user_id
        )
        
        if success > 0:
            coin_manager.deduct_coins(
                user_id,
                success,
                'reaction',
                f'Auto reaction to group {chat_id} message {message_id}'
            )
            logger.info(f"Deducted {success} coins from user {user_id} for automatic reactions")
        
        logger.info(
            f"Automatic reactions sent to group {chat_id}: "
            f"{success} success, {fail} failed"
        )
    except Exception as e:
        logger.error(f"Error in automatic group reaction: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    
    if update.message.forward_origin:
        forward_origin = update.message.forward_origin
        
        if hasattr(forward_origin, 'chat') and hasattr(forward_origin, 'chat'):
            forwarded_chat = getattr(forward_origin, 'chat', None)
            if not forwarded_chat:
                return
            channel_id = forwarded_chat.id
            channel_title = forwarded_chat.title or "Unknown"
            channel_username = f"@{forwarded_chat.username}" if forwarded_chat.username else "No username"
            
            await update.message.reply_text(
                f"✅ **Channel ID পাওয়া গেছে!**\n\n"
                f"📺 Channel: {channel_title}\n"
                f"🆔 Channel ID: `{channel_id}`\n"
                f"👤 Username: {channel_username}\n\n"
                f"এই ID টি `/configure` command এ ব্যবহার করতে পারবেন!"
            )
            return
        else:
            await update.message.reply_text(
                "⚠️ এই message টি একটি channel থেকে forward করা না।\n"
                "দয়া করে আপনার **channel** থেকে একটা post forward করুন।"
            )
            return
    
    if not update.message.text:
        return
    
    message_text = update.message.text.strip()
    user_id = update.message.from_user.id
    
    if context.user_data is not None and context.user_data.get('adding_bots'):
        await handle_bot_token_input(update, context)
        return
    
    if context.user_data is not None and context.user_data.get('configuring_channel'):
        await handle_channel_config_input(update, context)
        return
    
    telegram_link_pattern = r'https?://t\.me/([^/]+)/(\d+)'
    match = re.search(telegram_link_pattern, message_text)
    
    if match:
        await handle_manual_reaction(update, context, match)
    else:
        await update.message.reply_text(
            "ℹ️ Telegram post link পাঠান বা commands ব্যবহার করুন:\n\n"
            "/addbots - Bot tokens add করুন\n"
            "/configure - Channel configure করুন\n"
            "/get_channel_id - Channel ID বের করুন\n"
            "/status - Status দেখুন\n"
            "/help - Help দেখুন"
        )

async def handle_bot_token_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text or context.user_data is None:
        return
    
    text = update.message.text.strip().lower()
    user_id = update.message.from_user.id if update.message.from_user else None
    
    if text in ['done', 'finish', 'complete']:
        temp_tokens = context.user_data.get('temp_tokens', [])
        if not temp_tokens:
            await update.message.reply_text("❌ কোনো token add করা হয়নি!")
            context.user_data['adding_bots'] = False
            return
        
        keyboard = [
            [
                InlineKeyboardButton("🔒 Personal (শুধু আমার)", callback_data="bot_visibility_personal"),
                InlineKeyboardButton("🌍 Public (সবার জন্য)", callback_data="bot_visibility_public")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        msg = f"✅ **{len(temp_tokens)}টি Bot Token Ready!**\n\n"
        msg += "**🎯 Bot Visibility Selection:**\n\n"
        
        msg += "**🔒 Personal (Recommended for most users):**\n"
        msg += "✓ শুধু আপনি এই bots access করতে পারবেন\n"
        msg += "✓ আপনার channels এ এই bots ব্যবহার করতে পারবেন\n"
        msg += "✓ অন্যরা আপনার bots দেখতে/ব্যবহার করতে পারবে না\n"
        msg += "✓ Full control - যেকোনো সময় public করতে পারবেন\n\n"
        
        msg += "**🌍 Public (Share with community):**\n"
        msg += "✓ সবাই এই bots access করতে পারবে\n"
        msg += "✓ Community members আপনার bots ব্যবহার করতে পারবে\n"
        msg += "✓ `/public_bots` তে list হবে\n"
        msg += "✓ আপনিও ব্যবহার করতে পারবেন\n\n"
        
        msg += "**💡 কোনটা Choose করবেন?**\n"
        msg += "• নিজের জন্য → 🔒 Personal\n"
        msg += "• Community share → 🌍 Public\n"
        msg += "• Confused? → 🔒 Personal (পরে change করতে পারবেন)\n\n"
        
        msg += "**📝 Example:**\n"
        msg += "• Personal: আপনার business channel এর জন্য dedicated bots\n"
        msg += "• Public: Community কে help করার জন্য bots share\n\n"
        
        msg += "**Select করুন:**"
        
        await update.message.reply_text(msg, reply_markup=reply_markup)
        return
    
    if text == 'cancel':
        await update.message.reply_text("❌ Bot adding cancelled.")
        context.user_data['adding_bots'] = False
        context.user_data['temp_tokens'] = []
        return
    
    token = update.message.text.strip()
    if ':' in token and len(token) > 20:
        context.user_data.setdefault('temp_tokens', []).append(token)
        count = len(context.user_data['temp_tokens'])
        await update.message.reply_text(
            f"✅ Token #{count} added!\n\n"
            "আরো token পাঠান বা 'done' লিখুন।"
        )
    else:
        await update.message.reply_text(
            "❌ Invalid token format!\n"
            "Token format: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`"
        )

async def handle_channel_config_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text or not update.message.from_user or context.user_data is None:
        return
    
    text = update.message.text.strip()
    step = context.user_data.get('config_step')
    
    if text.lower() == 'cancel':
        await update.message.reply_text("❌ Configuration cancelled.")
        context.user_data['configuring_channel'] = False
        return
    
    if step == 'channel_id':
        channel_id = text
        if channel_id.startswith('@'):
            channel_id = channel_id[1:]
        
        context.user_data['temp_channel_id'] = channel_id
        context.user_data['config_step'] = 'reaction_pool'
        
        keyboard = []
        row = []
        for i, emoji in enumerate(AVAILABLE_REACTIONS):
            row.append(InlineKeyboardButton(emoji, callback_data=f"pool_{emoji}"))
            if (i + 1) % 6 == 0:
                keyboard.append(row)
                row = []
        if row:
            keyboard.append(row)
        
        keyboard.append([
            InlineKeyboardButton("✅ Done", callback_data="pool_done"),
            InlineKeyboardButton("All", callback_data="pool_all")
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        context.user_data['selected_reactions'] = []
        
        await update.message.reply_text(
            f"📺 Channel: `{channel_id}`\n\n"
            "🎯 Reaction pool select করুন:\n"
            "যেগুলো select করবেন, সেগুলো থেকে randomly pick হবে।",
            reply_markup=reply_markup
        )
    
    elif step == 'min_reactions':
        try:
            min_count = int(text)
            if min_count < 1:
                await update.message.reply_text("❌ Minimum 1 হতে হবে!")
                return
            
            context.user_data['temp_min_reactions'] = min_count
            context.user_data['config_step'] = 'max_reactions'
            
            await update.message.reply_text(
                f"✅ Minimum reactions: {min_count}\n\n"
                f"এখন **Maximum** reactions সংখ্যা দিন:\n"
                f"(Available bots: {bot_manager.get_bot_count()})"
            )
        except ValueError:
            await update.message.reply_text("❌ সংখ্যা লিখুন!")
    
    elif step == 'max_reactions':
        try:
            max_count = int(text)
            min_count = context.user_data.get('temp_min_reactions', 1)
            
            if max_count < min_count:
                await update.message.reply_text(
                    f"❌ Maximum ({max_count}) minimum ({min_count}) থেকে বেশি হতে হবে!"
                )
                return
            
            if max_count > bot_manager.get_bot_count():
                await update.message.reply_text(
                    f"⚠️ আপনার কাছে {bot_manager.get_bot_count()}টা bot আছে।\n"
                    f"Maximum {max_count} set করা হবে, কিন্তু actual limit হবে {bot_manager.get_bot_count()}।"
                )
            
            channel_id = context.user_data['temp_channel_id']
            reaction_pool = context.user_data.get('selected_reactions', ["👍"])
            user_id = update.message.from_user.id
            
            channel_config = ChannelConfig(
                channel_id=channel_id,
                reaction_pool=reaction_pool,
                min_reactions=min_count,
                max_reactions=max_count,
                enabled=True,
                configured_by=user_id
            )
            
            config_manager.set_channel_config(channel_id, channel_config)
            
            await update.message.reply_text(
                f"✅ **Configuration Saved!**\n\n"
                f"📺 Channel: `{channel_id}`\n"
                f"🎯 Reactions: {min_count}-{max_count}\n"
                f"🎨 Pool size: {len(reaction_pool)} reactions\n"
                f"✨ Status: Enabled\n\n"
                "Bot গুলো এখন channel এ admin বানান!"
            )
            
            context.user_data['configuring_channel'] = False
        except ValueError:
            await update.message.reply_text("❌ সংখ্যা লিখুন!")

async def handle_manual_reaction(update: Update, context: ContextTypes.DEFAULT_TYPE, match):
    if not update.message or not update.message.from_user:
        return
    
    user_id = update.message.from_user.id
    username = update.message.from_user.username or update.message.from_user.first_name
    
    if not coin_manager.user_exists(user_id):
        coin_manager.add_user(user_id, username)
    
    channel_username = match.group(1)
    message_id = int(match.group(2))
    
    if bot_manager.get_bot_count(user_id) == 0:
        await update.message.reply_text(
            "❌ কোনো bot configured নেই!\n"
            "প্রথমে `/addbots` command ব্যবহার করুন।"
        )
        return
    
    try:
        chat = await context.bot.get_chat(f"@{channel_username}")
        chat_id = chat.id
        
        status_msg = await update.message.reply_text(
            f"🔄 Processing...\n"
            f"📺 Channel: @{channel_username}\n"
            f"💬 Message: {message_id}\n\n"
            f"Checking bot membership..."
        )
        
        membership = await bot_manager.check_channel_membership(chat_id, user_id)
        
        if membership['member_count'] == 0:
            non_member_names = [bot['username'] for bot in membership['non_members']]
            await status_msg.edit_text(
                f"❌ **No Bots in Channel!**\n\n"
                f"📺 Channel: @{channel_username}\n"
                f"💬 Message: {message_id}\n\n"
                f"**কোনো bot এই channel এ নেই!**\n\n"
                f"**Missing Bots:**\n" + "\n".join(non_member_names) + "\n\n"
                f"**সমাধান:**\n"
                f"1. `/bot_list` দিয়ে bot usernames দেখুন\n"
                f"2. Bot গুলো channel এ admin বানান\n"
                f"3. `/add_guide` দেখুন step-by-step guide\n"
                f"4. `/check_channel {chat_id}` দিয়ে verify করুন"
            )
            return
        
        if membership['member_count'] < membership['total_bots']:
            missing_count = membership['total_bots'] - membership['member_count']
            await status_msg.edit_text(
                f"⚠️ **Some Bots Missing!**\n\n"
                f"📺 Channel: @{channel_username}\n"
                f"✅ {membership['member_count']} bots available\n"
                f"❌ {missing_count} bots missing\n\n"
                f"Sending reactions with available bots..."
            )
        else:
            await status_msg.edit_text(
                f"✅ All bots ready!\n\n"
                f"📺 Channel: @{channel_username}\n"
                f"🎯 Sending reactions..."
            )
        
        channel_config = config_manager.get_channel_config(str(chat_id))
        
        if not channel_config:
            estimated_reactions = min(3, membership['member_count'])
        else:
            estimated_reactions = min(
                channel_config.get_random_count(),
                membership['member_count'],
                len(channel_config.reaction_pool)
            )
        
        balance = coin_manager.get_balance(user_id)
        if not balance or balance.balance < estimated_reactions:
            balance_amount = balance.balance if balance else 0
            await status_msg.edit_text(
                f"❌ **Insufficient Jaora Coins!**\n\n"
                f"💰 Your Balance: {balance_amount} coins\n"
                f"💸 Required: ~{estimated_reactions} coins\n\n"
                f"**💡 Earn More Coins:**\n"
                f"• Share referral link: `/referral` (100 coins/referral)\n"
                f"• Ask friends to transfer: `/transfer`\n\n"
                f"**📊 Current:**\n"
                f"• Available bots: {membership['member_count']}\n"
                f"• Estimated reactions: {estimated_reactions}\n"
                f"• Cost: 1 coin = 1 reaction"
            )
            return
        
        success, fail = await bot_manager.send_reactions_to_post(
            chat_id, message_id, channel_config, user_id=user_id, check_membership=True
        )
        
        total_reactions = success
        if total_reactions > 0:
            coin_manager.deduct_coins(
                user_id,
                total_reactions,
                'reaction',
                f'Manual reaction to {channel_username}/{message_id}'
            )
        
        new_balance = coin_manager.get_balance(user_id)
        new_balance_amount = new_balance.balance if new_balance else 0
        
        result_msg = f"{'✅' if fail == 0 else '⚠️'} **Reactions Sent!**\n\n"
        result_msg += f"📺 Channel: @{channel_username}\n"
        result_msg += f"💬 Message ID: {message_id}\n\n"
        result_msg += f"**Results:**\n"
        result_msg += f"✨ Success: {success}\n"
        result_msg += f"❌ Failed: {fail}\n"
        result_msg += f"🤖 Bots used: {membership['member_count']}/{membership['total_bots']}\n\n"
        result_msg += f"💰 **Coins:**\n"
        result_msg += f"• Spent: {total_reactions} coins\n"
        result_msg += f"• Balance: {new_balance_amount} coins\n"
        
        if fail > 0:
            result_msg += f"\n⚠️ **Note:**\n"
            result_msg += f"{fail} reactions failed। Bot গুলো channel এ admin আছে কিনা check করুন।\n"
            result_msg += f"Use: `/check_channel {chat_id}`"
        
        if new_balance_amount < 10:
            result_msg += f"\n\n⚠️ **Low Balance Warning!**\n"
            result_msg += f"আপনার balance কম হয়ে গেছে। `/referral` দিয়ে আরো coins earn করুন!"
        
        await status_msg.edit_text(result_msg)
        logger.info(f"Manual reactions sent: {success} success, {fail} failed, {total_reactions} coins deducted")
        
    except Exception as e:
        error_msg = f"❌ **Error!**\n\n"
        error_msg += f"Error: {str(e)}\n\n"
        error_msg += "**সম্ভাব্য কারণ:**\n"
        error_msg += "1. Channel টি সঠিক না বা পাওয়া যায়নি\n"
        error_msg += "2. Channel username ভুল\n"
        error_msg += "3. Bot গুলোর access নেই\n\n"
        error_msg += "**সমাধান:**\n"
        error_msg += "• Link check করুন\n"
        error_msg += "• `/bot_list` দিয়ে bots দেখুন\n"
        error_msg += "• `/add_guide` follow করুন"
        
        await update.message.reply_text(error_msg)
        logger.error(f"Error sending manual reaction: {e}")

async def handle_reaction_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.data or context.user_data is None:
        return
    
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id if query.from_user else None
    
    if data.startswith("bot_visibility_"):
        is_public = data == "bot_visibility_public"
        temp_tokens = context.user_data.get('temp_tokens', [])
        
        if not temp_tokens:
            await query.edit_message_text("❌ কোনো token পাওয়া যায়নি!")
            return
        
        for token in temp_tokens:
            config_manager.add_bot_token(token, owner_user_id=user_id, is_public=is_public)
        
        bot_manager.reload_bots()
        
        visibility_text = "Public (সবাই ব্যবহার করতে পারবে)" if is_public else "Personal (শুধু আপনার)"
        
        await query.edit_message_text(
            f"✅ {len(temp_tokens)}টি bot token successfully add হয়েছে!\n\n"
            f"**Visibility:** {visibility_text}\n"
            f"**Total accessible bots:** {bot_manager.get_bot_count(user_id)}\n\n"
            "এখন `/verify` দিয়ে bots verify করুন।\n"
            "বা `/bot_list` দিয়ে আপনার bots দেখুন।"
        )
        
        context.user_data['adding_bots'] = False
        context.user_data['temp_tokens'] = []
        return
    
    if data.startswith("pool_"):
        emoji = data.replace("pool_", "")
        selected = context.user_data.setdefault('selected_reactions', [])
        
        if emoji == "done":
            if not selected:
                selected = ["👍", "❤️", "🔥"]
            
            context.user_data['config_step'] = 'min_reactions'
            
            if query.message:
                await query.edit_message_text(
                    f"✅ {len(selected)} reactions selected!\n\n"
                    f"Selected: {', '.join(selected[:10])}\n\n"
                    f"এখন **Minimum** reactions সংখ্যা দিন:\n"
                    f"(প্রতিটা post এ কমপক্ষে কয়টা reaction পাঠাবে)"
                )
            return
        
        elif emoji == "all":
            context.user_data['selected_reactions'] = AVAILABLE_REACTIONS.copy()
            await query.answer("✅ All reactions selected!")
            return
        
        if emoji in selected:
            selected.remove(emoji)
        else:
            selected.append(emoji)
        
        await query.answer(f"{'✅ Added' if emoji in selected else '❌ Removed'}: {emoji}")

def main():
    main_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not main_token:
        logger.error("TELEGRAM_BOT_TOKEN not found!")
        print("❌ Error: TELEGRAM_BOT_TOKEN environment variable is required!")
        print("This is the main control bot token. Set it in Secrets.")
        return
    
    application = Application.builder().token(main_token).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("addbots", addbots_command))
    application.add_handler(CommandHandler("bot_list", bot_list_command))
    application.add_handler(CommandHandler("configure", configure_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("verify", verify_bots_command))
    application.add_handler(CommandHandler("verify_public", verify_public_bots_command))
    application.add_handler(CommandHandler("get_channel_id", get_channel_id_command))
    application.add_handler(CommandHandler("check_channel", check_channel_command))
    application.add_handler(CommandHandler("add_guide", add_guide_command))
    application.add_handler(CommandHandler("balance", balance_command))
    application.add_handler(CommandHandler("referral", referral_command))
    application.add_handler(CommandHandler("transfer", transfer_command))
    application.add_handler(CommandHandler("transactions", transactions_command))
    application.add_handler(CommandHandler("public_bots", public_bots_command))
    application.add_handler(CommandHandler("bot_stats", bot_stats_command))
    application.add_handler(CommandHandler("make_public", make_public_command))
    application.add_handler(CommandHandler("make_private", make_private_command))
    application.add_handler(CommandHandler("bot_transfer", bot_transfer_command))
    
    application.add_handler(CallbackQueryHandler(handle_reaction_callback))
    
    application.add_handler(MessageHandler(
        filters.ChatType.CHANNEL,
        handle_channel_post
    ))
    
    application.add_handler(MessageHandler(
        filters.ChatType.GROUPS,
        handle_group_message
    ))
    
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE,
        handle_message
    ))
    
    logger.info("Multi-Bot Reaction System starting...")
    print("🤖 Multi-Bot Reaction System Started!")
    print(f"📊 Active bots: {bot_manager.get_bot_count()}")
    config = config_manager.load_config()
    print(f"📺 Configured channels: {len(config.channels)}")
    print("\nUse /addbots to add bot tokens")
    print("Use /configure to setup channels")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
