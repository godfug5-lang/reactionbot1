# Multi-Bot Telegram Reaction System 🤖

একটি advanced Telegram bot system যা একাধিক bot ব্যবহার করে একই post এ multiple reactions পাঠাতে পারে।

## ✨ Key Features

1. **Multi-Bot System**: 5-15টা bot একসাথে চালান এবং একটা post এ multiple reactions পাঠান
2. **Jaora Coin Economy**: Virtual currency system দিয়ে reactions control করুন
3. **Per-Channel Configuration**: প্রতিটা channel/group এর জন্য আলাদা settings
4. **Random Reaction Count**: কখনো 5টা, কখনো 7টা, কখনো 11টা - randomly!
5. **Smart Coordination**: Duplicate reactions এড়ানো হয়
6. **Referral System**: Friends refer করে unlimited coins earn করুন
7. **Automatic Mode**: নতুন post এ automatic reaction পাঠান (admin configured, FREE)
8. **Manual Mode**: যেকোনো post link দিয়ে manually reaction পাঠান (coins required)

## 🎯 কিভাবে কাজ করে?

### Telegram API Limitation
- প্রতিটা bot শুধুমাত্র **1টা reaction** পাঠাতে পারে
- একটা post এ 5-11টা reaction পাঠাতে হলে **5-11টা bot** দরকার
- এই system এটাই করে - একাধিক bot coordinate করে!

## 🚀 Setup Instructions

### Step 1: Main Bot Token Configure করুন

1. Telegram এ [@BotFather](https://t.me/BotFather) কে খুলুন
2. `/newbot` command পাঠান এবং একটা bot তৈরি করুন
3. Bot token copy করুন
4. Replit Secrets এ যান:
   - **Key**: `TELEGRAM_BOT_TOKEN`
   - **Value**: আপনার main bot token

এই bot টি control bot হিসেবে কাজ করবে (configuration এর জন্য)।

### Step 2: Additional Bot Tokens তৈরি করুন

যত বেশি reaction চান, তত বেশি bot লাগবে:

1. [@BotFather](https://t.me/BotFather) এ আরো bots তৈরি করুন
2. প্রতিটা bot এর token save করে রাখুন
3. Minimum 5টা, Maximum 15টা bot বানান

**উদাহরণ:**
- 5-7টা reaction চাইলে → 7-8টা bot বানান
- 8-11টা reaction চাইলে → 11-12টা bot বানান

### Step 3: Bot System চালু করুন

1. Replit এ **Run** button চাপুন
2. Bot চালু হবে

### Step 4: Additional Bots Add করুন

1. Main bot কে private message করুন
2. `/start` command পাঠান (আপনি admin হয়ে যাবেন)
3. `/addbots` command পাঠান
4. একটার পর একটা bot token পাঠান:
   ```
   1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   5678901234:XYZabcDEFghiJKLmnoPQRstuVWX
   ... (আরো tokens)
   ```
5. শেষ হলে `done` লিখুন

### Step 5: Bots Verify করুন

```
/verify
```

এটা দিয়ে:
- সব bots verify হবে এবং সঠিকভাবে কাজ করছে কিনা দেখবে
- ✨ **Auto Cleanup**: Invalid/unknown bots automatically remove হয়ে যাবে!

### Step 6: Channel Configure করুন

1. `/configure` command পাঠান
2. আপনার channel ID অথবা username দিন:
   - Channel ID: `-1001234567890`
   - অথবা Username: `@your_channel`

3. **Reaction Pool Select করুন:**
   - কোন কোন reactions চান সেগুলো select করুন
   - Multiple reactions select করতে পারবেন
   - Bot randomly এগুলো থেকে pick করবে
   - "All" button চাপলে সব reactions select হবে
   - Done চাপুন

4. **Minimum Reactions সংখ্যা দিন:**
   ```
   5
   ```
   (প্রতিটা post এ minimum 5টা reaction)

5. **Maximum Reactions সংখ্যা দিন:**
   ```
   11
   ```
   (প্রতিটা post এ maximum 11টা reaction)

Configuration save হয়ে যাবে!

### Step 7: Bots গুলো Channel এ Add করুন

1. আপনার Telegram channel এ যান
2. **সব bot গুলো** channel এ add করুন
3. প্রতিটা bot কে **Admin** বানান
4. Permissions দিন:
   - ✅ Post Messages (অথবা Manage Messages)

**Important:** সব bots কে admin বানাতে হবে, নাহলে reaction পাঠাতে পারবে না!

## 🪙 Jaora Coin Economy System

**Jaora Coin** হলো এই bot এর virtual currency যা reactions পাঠাতে ব্যবহার করা হয়।

### 💰 Coin Economics:
- **1 Jaora Coin = 1 Reaction**
- Welcome Bonus: **500 coins** (প্রথম `/start` এ)
- Referral Bonus: **100 coins** (আপনি + friend উভয়ে)

### 📥 কিভাবে Coins Earn করবেন:

#### 1️⃣ **Welcome Bonus** (500 coins)
```
/start
```
প্রথমবার bot ব্যবহার করলে স্বয়ংক্রিয়ভাবে 500 coins পাবেন!

#### 2️⃣ **Referral System** (100 coins per referral)
```
/referral
```
- আপনার unique referral link পাবেন
- বন্ধুদের সাথে share করুন
- প্রতিটি নতুন user join করলে:
  - আপনি পাবেন: 100 coins
  - আপনার বন্ধু পাবেন: 100 coins (+ 500 welcome bonus)

**Example:**
```
Your link: https://t.me/YourBot?start=123456789
10 friends joined = 10 × 100 = 1000 coins! 🎉
```

#### 3️⃣ **Coin Transfer** (Receive from others)
```
/transfer <user_id> <amount>
```
অন্যরা আপনাকে coins পাঠাতে পারবে।

### 💸 কিভাবে Coins ব্যয় করবেন:

#### Manual Reactions:
1. যেকোনো Telegram post link copy করুন
2. Bot এ পাঠান: `https://t.me/channel/123`
3. Bot balance check করবে
4. প্রতিটা reaction এর জন্য 1 coin deduct হবে
5. Reactions পাঠানো হবে!

**Example:**
```
Post link পাঠালেন
Bot 7টা reaction পাঠালো
Cost: 7 coins
New balance: 493 coins
```

### 🔍 Coin Management Commands:

#### Check Balance:
```
/balance
```
দেখবেন:
- Current balance
- Total earned
- Total spent
- Referral count

#### Transfer Coins:
```
/transfer 123456789 50
```
User ID 123456789 কে 50 coins পাঠাবে।

#### Transaction History:
```
/transactions
```
আপনার সব transaction history দেখুন।

### ⚠️ Important Notes:

**Automatic Reactions (FREE):**
- Admin যদি channel configure করে থাকে
- নতুন post এ automatic reactions যাবে
- এতে কোনো coins লাগবে না!

**Manual Reactions (PAID):**
- যেকোনো post link পাঠালে
- Balance check করা হবে
- প্রতিটা reaction = 1 coin
- Insufficient balance হলে warning পাবেন

**Balance Warnings:**
- Balance 10 এর নিচে হলে low balance warning
- Insufficient balance হলে reaction যাবে না
- `/referral` দিয়ে আরো coins earn করুন

## 📖 Commands

### Admin Commands:
- `/start` - Bot শুরু করুন এবং admin হন
- `/addbots` - Multiple bot tokens add করুন
- `/configure` - Channel settings configure করুন
- `/status` - Current configuration এবং bots দেখুন
- `/verify` - All bots verify করুন (auto cleanup invalid bots)
- `/help` - Help guide দেখুন

### Coin Commands (All Users):
- `/balance` - আপনার coin balance এবং stats দেখুন
- `/referral` - Referral link generate করুন
- `/transfer <user_id> <amount>` - অন্যকে coins পাঠান
- `/transactions` - Transaction history দেখুন

## 🎯 Usage Examples

### Automatic Reactions (Recommended)

1. Channel configure করুন (Step 6)
2. All bots কে channel এ admin বানান (Step 7)
3. নতুন post করুন
4. Bot গুলো automatically random reactions পাঠাবে!

**Example:**
- Channel configured: 5-11 reactions
- Reaction pool: 👍, ❤️, 🔥, 🎉, 😍, 🤩, 💯, 🚀
- Post করলেন
- Bot randomly 7টা reaction পাঠালো: 👍, ❤️, 🔥, 🎉, 🤩, 💯, 🚀

### Manual Reactions

1. Bot এর সাথে private chat করুন
2. যেকোনো post এর link copy করুন
3. Bot এ পাঠান:
   ```
   https://t.me/your_channel/123
   ```
4. Bot গুলো সেই post এ reaction পাঠাবে!

## 📊 Status Check

কখনো check করতে চাইলে:

```
/status
```

এটা দেখাবে:
- কতগুলো bot active
- সব bot tokens (partial, security এর জন্য)
- Configured channels এবং তাদের settings

## 🔧 Configuration Details

### Config File: `bot_config.json`

System automatically একটা config file তৈরি করে:

```json
{
  "tokens": [
    "bot_token_1",
    "bot_token_2",
    "bot_token_3"
  ],
  "channels": {
    "-1001234567890": {
      "channel_id": "-1001234567890",
      "reaction_pool": ["👍", "❤️", "🔥", "🎉", "😍"],
      "min_reactions": 5,
      "max_reactions": 11,
      "enabled": true
    }
  },
  "admin_user_id": 123456789
}
```

**Important:** এই file automatically manage হয়, manually edit করার দরকার নেই।

## 💡 Tips & Best Practices

### Optimal Bot Count:
- **5-7 reactions চাইলে:** 7-8টা bot যথেষ্ট
- **8-11 reactions চাইলে:** 11-12টা bot নিন
- **Extra bots:** Backup হিসেবে 1-2টা extra রাখুন

### Reaction Pool Selection:
- **Small pool (5-10 reactions):** বেশি repetition হবে
- **Large pool (20+ reactions):** বেশি variety হবে
- **Recommended:** 15-20টা popular reactions

### Random Count Range:
- **Fixed count:** min = max (যেমন: 7-7)
- **Small range:** 5-7 (predictable)
- **Large range:** 3-15 (very random!)

### Multiple Channels:
- প্রতিটা channel আলাদাভাবে configure করতে পারবেন
- আলাদা reaction pools
- আলাদা reaction counts
- কোনো channel disable করতে পারবেন

## 🔧 Troubleshooting

### Bot reactions পাঠাচ্ছে না?

**Check করুন:**
1. ✅ All bots channel এ added আছে কিনা
2. ✅ All bots admin permission আছে কিনা
3. ✅ "Post Messages" permission দেওয়া আছে কিনা
4. ✅ Channel টি `/configure` করা আছে কিনা
5. ✅ Channel এর `enabled: true` আছে কিনা

**Verify করুন:**
```
/status    # Channel configured কিনা দেখুন
/verify    # All bots working কিনা দেখুন
```

### কিছু bots কাজ করছে না?

1. `/verify` command run করুন
2. ✨ **Auto Cleanup**: Invalid bots automatically remove হয়ে যাবে!
3. নতুন/valid bot tokens add করুন `/addbots` দিয়ে
4. যদি token regenerate করতে হয়, [@BotFather](https://t.me/BotFather) এ যান

### Duplicate reactions আসছে?

- System automatically duplicates avoid করার চেষ্টা করে
- কিন্তু যদি reaction pool ছোট হয়, আর reaction count বেশি হয়, তাহলে হতে পারে
- **Solution:** Reaction pool বড় করুন

### Configuration reset করতে চাইলে?

`bot_config.json` file delete করুন এবং bot restart করুন। Fresh start হবে।

## ⚙️ Technical Details

### Architecture:
- **Main Bot:** Configuration এবং control (TELEGRAM_BOT_TOKEN)
- **Worker Bots:** Actual reactions পাঠায় (config file থেকে)
- **Config Manager:** JSON-based configuration storage
- **Bot Manager:** Multi-bot coordination এবং reaction distribution

### Technology Stack:
- **Language:** Python 3.11
- **Library:** python-telegram-bot v22.5
- **Storage:** JSON file-based configuration
- **Hosting:** Replit

### File Structure:
```
.
├── main.py              # Main application & command handlers
├── config_manager.py    # Configuration management
├── bot_manager.py       # Multi-bot coordination
├── bot_config.json      # Bot tokens & channel settings (auto-generated)
├── README.md            # This file
├── replit.md           # Project documentation
├── pyproject.toml      # Python dependencies
└── uv.lock             # Locked dependencies
```

## 🔒 Security

- Main bot token → Replit Secrets (`TELEGRAM_BOT_TOKEN`)
- Worker bot tokens → `bot_config.json` (automatically added to `.gitignore`)
- Config file never commits to git
- Tokens partially hidden in `/status` command

## 📝 Example Workflow

**Complete Setup Example:**

1. Create 8 bots via BotFather
2. Set main bot token in Secrets
3. Run the bot
4. `/start` in private chat
5. `/addbots` and paste 7 worker bot tokens
6. `/verify` to check all bots
7. `/configure` for channel @mychannel
8. Select 15 reactions from pool
9. Set min: 5, max: 10
10. Add all 8 bots as admin to @mychannel
11. Post something
12. Watch 5-10 random reactions appear! 🎉

## 📄 License

Free to use!

## 🤝 Support

যেকোনো সমস্যা হলে bot এ `/help` command ব্যবহার করুন।

---

**Made with ❤️ for Telegram power users!**
