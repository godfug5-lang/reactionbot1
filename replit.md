# Multi-Bot Telegram Reaction System

## Overview
This project is an advanced Python Telegram bot system designed to overcome Telegram's limitation of one reaction per message per bot. It achieves this by coordinating multiple bots to send numerous reactions to the same post, offering a robust solution for enhanced user engagement. The system is fully implemented and operational.

**Business Vision**: To provide a scalable and efficient solution for Telegram users and channel owners to amplify message engagement beyond native platform limitations.
**Market Potential**: Appeals to content creators, marketers, and community managers on Telegram seeking to increase visibility and interaction on their posts.
**Project Ambition**: To be the leading, most reliable, and feature-rich multi-reaction bot system on Telegram, continuously evolving with user needs and platform changes.

## User Preferences
- User prefers Bangla language for instructions
- Wants multi-bot system for multiple reactions
- Needs per-channel configuration
- Wants random reaction counts
- Prefers automatic mode for channels

## System Architecture

### Technology Stack
- **Language**: Python 3.11
- **Framework**: `python-telegram-bot` (v22.5)
- **Hosting**: Replit
- **Database**: PostgreSQL (main storage), SQLite (for `coin_manager.py`)

### Core Components and Design
1.  **Main Bot (Control Bot)**: Handles all user commands and configuration. Its token is stored in Replit Secrets. It acts solely as a configuration and control interface and does not send reactions itself.
2.  **Worker Bots**: These bots send the actual reactions. Their tokens are managed by the `MultiBotManager` and stored securely. The system coordinates 5-15 worker bots to distribute reactions and avoid duplicates.
3.  **Configuration Manager**: Manages system configurations, including bot tokens, per-channel settings, and admin users. It utilizes PostgreSQL for persistent storage, with in-memory caching for performance.
4.  **Bot Manager**: Initializes, manages, and coordinates multiple `python-telegram-bot` instances. It includes a smart distribution algorithm for reactions, ensuring randomness and avoiding duplicates across available bots, leveraging asynchronous operations for efficiency.
5.  **Coin Manager**: Implements a virtual currency system ("Jaora Coins") using an SQLite database. It supports welcome bonuses, a referral system, P2P transfers, transaction logging, and coin deduction for reactions.
6.  **UI/UX**: Features interactive inline keyboards for configuration (`/configure`, `/addbots`) and status checks (`/status`). Design prioritizes clear user feedback and intuitive workflows.
7.  **Performance Optimization**: Incorporates PostgreSQL connection pooling and in-memory caching with a 30-second TTL to minimize database load and improve response times. Database indexes are applied to frequently queried columns.
8.  **Automated Cleanup**: Includes a `verify_and_cleanup_bots()` function that automatically removes invalid or non-functional bot tokens from the system.
9.  **Public/Personal Bot System**: Allows users to designate their added bots as 'public' for community sharing or 'personal' for private use, enhancing bot discovery and privacy.
10. **Advanced Statistics**: Tracks bot performance and user activity, providing detailed analytics via commands like `/bot_stats` and database views (`bot_performance_view`, `user_bot_summary`, `system_overview`).

### Key Features
-   **Multi-Bot Coordination**: Enables 5-15 bots to work together, each sending a unique reaction, orchestrated by a smart distribution algorithm.
-   **Per-Channel Configuration**: Allows separate, customizable settings for each channel or group, including reaction pools, random reaction counts (min-max range), and enablement status.
-   **Reaction Pool Selection**: Users can select from 69 available Telegram reactions, with the system randomly picking from the chosen pool and automatically avoiding duplicates.
-   **Automatic Mode**: Monitors new posts in configured channels/groups and automatically applies reactions based on set configurations.
-   **Manual Mode**: Allows users to trigger reactions on specific posts by providing a link, utilizing channel configurations or default settings.
-   **Jaora Coin Economy**: Integrates a virtual currency for manual and automatic reactions, including bonuses, referrals, and P2P transfers.
-   **User-specific Channel Visibility**: The `/status` command displays only channels configured by the requesting user, enhancing privacy.

## External Dependencies
-   **Telegram Bot API**: Core communication with the Telegram platform.
-   **PostgreSQL**: Primary database for all persistent system configurations, bot tokens, channel settings, and logs.
-   **SQLite**: Used specifically by the `coin_manager.py` for managing user balances and transaction history.