import asyncio
import logging
import random
from typing import List, Optional
from telegram import Bot, ReactionTypeEmoji
from config_manager import ConfigManager, ChannelConfig

logger = logging.getLogger(__name__)

class MultiBotManager:
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.bots: List[Bot] = []
        self.initialize_bots()
    
    def initialize_bots(self):
        """Initialize all public bots - this is the global bot pool"""
        self.bots = []
        tokens = self.config_manager.get_bot_tokens()
        for token in tokens:
            try:
                bot = Bot(token=token)
                self.bots.append(bot)
                logger.info(f"Initialized bot with token: {token[:10]}...")
            except Exception as e:
                logger.error(f"Failed to initialize bot: {e}")
    
    def reload_bots(self):
        """Reload all public bots"""
        self.initialize_bots()
    
    def get_user_bots(self, user_id: int) -> List[Bot]:
        """Get bots accessible to a specific user (personal + public)"""
        tokens = self.config_manager.get_bot_tokens(user_id)
        user_bots = []
        for token in tokens:
            try:
                bot = Bot(token=token)
                user_bots.append(bot)
            except Exception as e:
                logger.error(f"Failed to initialize user bot: {e}")
        return user_bots
    
    def get_user_bots_with_tokens(self, user_id: int) -> List[tuple[Bot, str]]:
        """Get bots with their tokens (Bot, token) tuples"""
        tokens = self.config_manager.get_bot_tokens(user_id)
        user_bots_tokens = []
        for token in tokens:
            try:
                bot = Bot(token=token)
                user_bots_tokens.append((bot, token))
            except Exception as e:
                logger.error(f"Failed to initialize user bot with token {token[:10]}...: {e}")
        return user_bots_tokens
    
    def get_all_bots_with_tokens(self) -> List[tuple[Bot, str]]:
        """Get all public bots with their tokens"""
        tokens = self.config_manager.get_bot_tokens()
        bots_tokens = []
        for token in tokens:
            try:
                bot = Bot(token=token)
                bots_tokens.append((bot, token))
            except Exception as e:
                logger.error(f"Failed to initialize bot with token {token[:10]}...: {e}")
        return bots_tokens
    
    def get_bot_count(self, user_id: Optional[int] = None) -> int:
        """Get count of accessible bots for a user"""
        if user_id is None:
            return len(self.bots)
        else:
            tokens = self.config_manager.get_bot_tokens(user_id)
            return len(tokens)
    
    async def send_reactions_to_post(
        self, 
        chat_id: int, 
        message_id: int,
        channel_config: Optional[ChannelConfig] = None,
        user_id: Optional[int] = None,
        check_membership: bool = False
    ) -> tuple[int, int]:
        # Get bots with their tokens as tuples - this preserves pairing throughout
        if user_id is not None:
            bots_tokens_to_use = self.get_user_bots_with_tokens(user_id)
        else:
            bots_tokens_to_use = self.get_all_bots_with_tokens()
        
        # If check_membership is True, filter to only include channel member bots
        if check_membership:
            membership = await self.check_channel_membership(chat_id, user_id)
            member_usernames = {info['username'] for info in membership['members']}
            
            filtered_bots_tokens = []
            for bot, token in bots_tokens_to_use:
                try:
                    me = await bot.get_me()
                    if f"@{me.username}" in member_usernames:
                        filtered_bots_tokens.append((bot, token))
                except Exception as e:
                    logger.error(f"Error checking bot membership: {e}")
            
            bots_tokens_to_use = filtered_bots_tokens
        
        if not bots_tokens_to_use:
            logger.warning("No bots available to send reactions")
            return 0, 0
        
        if channel_config is None:
            channel_config = ChannelConfig(
                channel_id=str(chat_id),
                reaction_pool=["👍", "❤️", "🔥"],
                min_reactions=1,
                max_reactions=min(3, len(bots_tokens_to_use))
            )
        
        reaction_count = min(
            channel_config.get_random_count(),
            len(bots_tokens_to_use),
            len(channel_config.reaction_pool)
        )
        
        selected_reactions = random.sample(
            channel_config.reaction_pool,
            min(reaction_count, len(channel_config.reaction_pool))
        )
        
        # Select random (bot, token) tuples - pairing is preserved
        selected_bots_tokens = random.sample(bots_tokens_to_use, min(reaction_count, len(bots_tokens_to_use)))
        
        tasks = []
        for (bot, token), reaction in zip(selected_bots_tokens, selected_reactions):
            task = self._send_single_reaction_with_stats(bot, token, chat_id, message_id, reaction)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        success_count = sum(1 for r in results if r is True)
        fail_count = len(results) - success_count
        
        logger.info(
            f"Sent {success_count}/{len(results)} reactions to "
            f"chat {chat_id}, message {message_id}"
        )
        
        return success_count, fail_count
    
    async def _send_single_reaction_with_stats(
        self,
        bot: Bot,
        token: Optional[str],
        chat_id: int,
        message_id: int,
        reaction: str
    ) -> bool:
        """Send reaction and track statistics"""
        success = await self._send_single_reaction(bot, chat_id, message_id, reaction)
        
        # Update stats if we have the token
        if token:
            if success:
                self.config_manager.update_bot_stats(token, reactions_sent=1, reactions_failed=0)
            else:
                self.config_manager.update_bot_stats(token, reactions_sent=0, reactions_failed=1)
        
        return success
    
    async def _send_single_reaction(
        self,
        bot: Bot,
        chat_id: int,
        message_id: int,
        reaction: str
    ) -> bool:
        try:
            await bot.set_message_reaction(
                chat_id=chat_id,
                message_id=message_id,
                reaction=[ReactionTypeEmoji(reaction)],
                is_big=False
            )
            logger.info(f"Bot sent reaction '{reaction}' to message {message_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to send reaction '{reaction}': {e}")
            return False
    
    async def verify_bots(self) -> List[dict]:
        results = []
        for i, bot in enumerate(self.bots):
            try:
                me = await bot.get_me()
                results.append({
                    'index': i + 1,
                    'username': me.username,
                    'name': me.first_name,
                    'status': 'active',
                    'is_valid': True
                })
            except Exception as e:
                results.append({
                    'index': i + 1,
                    'username': 'Unknown',
                    'name': 'Unknown',
                    'status': f'error: {str(e)}',
                    'is_valid': False
                })
        return results
    
    async def verify_and_cleanup_bots(self, user_id: Optional[int] = None) -> dict:
        """Verify user's owned bots and remove invalid ones automatically"""
        if user_id is not None:
            tokens = self.config_manager.get_user_owned_bot_tokens(user_id)
        else:
            tokens = self.config_manager.get_bot_tokens()
        
        if not tokens:
            return {
                'valid': [],
                'invalid': [],
                'removed_count': 0,
                'remaining_count': 0
            }
        
        valid_bots = []
        invalid_bots = []
        tokens_to_remove = []
        
        for i, token in enumerate(tokens):
            try:
                bot = Bot(token=token)
                me = await bot.get_me()
                
                username = me.username or 'unknown'
                name = me.first_name or 'Unknown Bot'
                
                self.config_manager.update_bot_info(token, username, name, 'active')
                
                valid_bots.append({
                    'index': i + 1,
                    'username': username,
                    'name': name,
                    'status': 'active',
                    'is_valid': True
                })
                logger.info(f"Verified bot: @{username}")
            except Exception as e:
                invalid_bots.append({
                    'index': i + 1,
                    'username': 'Unknown',
                    'name': 'Unknown',
                    'status': f'error: {str(e)}',
                    'is_valid': False
                })
                tokens_to_remove.append(token)
                logger.error(f"Failed to verify bot token {token[:10]}...: {e}")
        
        for token in tokens_to_remove:
            self.config_manager.remove_bot_token(token)
        
        if tokens_to_remove:
            self.reload_bots()
        
        return {
            'valid': valid_bots,
            'invalid': invalid_bots,
            'removed_count': len(tokens_to_remove),
            'remaining_count': len(valid_bots)
        }
    
    async def verify_and_cleanup_public_bots(self) -> dict:
        """Verify all public bots and remove invalid ones (admin only)"""
        conn = self.config_manager.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT token FROM bot_tokens WHERE is_active = true AND is_public = true ORDER BY id")
            public_tokens = [row['token'] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting public bot tokens: {e}")
            public_tokens = []
        finally:
            self.config_manager.return_connection(conn)
        
        if not public_tokens:
            return {
                'valid': [],
                'invalid': [],
                'removed_count': 0,
                'remaining_count': 0
            }
        
        valid_bots = []
        invalid_bots = []
        tokens_to_remove = []
        
        for i, token in enumerate(public_tokens):
            try:
                bot = Bot(token=token)
                me = await bot.get_me()
                
                username = me.username or 'unknown'
                name = me.first_name or 'Unknown Bot'
                
                self.config_manager.update_bot_info(token, username, name, 'active')
                
                valid_bots.append({
                    'index': i + 1,
                    'username': username,
                    'name': name,
                    'status': 'active',
                    'is_valid': True
                })
                logger.info(f"Verified public bot: @{username}")
            except Exception as e:
                invalid_bots.append({
                    'index': i + 1,
                    'username': 'Unknown',
                    'name': 'Unknown',
                    'status': f'error: {str(e)}',
                    'is_valid': False
                })
                tokens_to_remove.append(token)
                logger.error(f"Failed to verify public bot token {token[:10]}...: {e}")
        
        for token in tokens_to_remove:
            self.config_manager.remove_bot_token(token)
        
        if tokens_to_remove:
            self.reload_bots()
        
        return {
            'valid': valid_bots,
            'invalid': invalid_bots,
            'removed_count': len(tokens_to_remove),
            'remaining_count': len(valid_bots)
        }
    
    async def get_bot_usernames(self) -> List[str]:
        usernames = []
        for bot in self.bots:
            try:
                me = await bot.get_me()
                if me.username:
                    usernames.append(f"@{me.username}")
            except Exception as e:
                logger.error(f"Failed to get bot info: {e}")
        return usernames
    
    async def get_member_bots(self, chat_id: int, user_id: Optional[int] = None) -> List[Bot]:
        membership = await self.check_channel_membership(chat_id, user_id)
        
        bots_to_check = self.get_user_bots(user_id) if user_id else self.bots
        
        member_bots = []
        for i, bot in enumerate(bots_to_check):
            try:
                me = await bot.get_me()
                for member_info in membership['members']:
                    if f"@{me.username}" == member_info['username']:
                        member_bots.append(bot)
                        break
            except Exception as e:
                logger.error(f"Error checking bot membership: {e}")
        
        return member_bots
    
    async def check_channel_membership(self, chat_id: int, user_id: Optional[int] = None) -> dict:
        bots_to_check = self.get_user_bots(user_id) if user_id else self.bots
        
        if not bots_to_check:
            return {
                'members': [],
                'non_members': [],
                'total_bots': 0,
                'member_count': 0
            }
        
        members = []
        non_members = []
        
        tasks = []
        for bot in bots_to_check:
            task = self._check_bot_membership(bot, chat_id)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            if isinstance(result, dict):
                if result['is_member']:
                    members.append(result)
                else:
                    non_members.append(result)
            else:
                logger.error(f"Exception in membership check for bot {i}: {result}")
                non_members.append({
                    'username': f'Bot #{i+1}',
                    'name': 'Error',
                    'is_member': False,
                    'is_admin': False,
                    'status': 'error',
                    'error': str(result)
                })
        
        logger.info(
            f"Membership check for chat {chat_id}: "
            f"{len(members)} members, {len(non_members)} non-members"
        )
        
        return {
            'members': members,
            'non_members': non_members,
            'total_bots': len(bots_to_check),
            'member_count': len(members)
        }
    
    async def _check_bot_membership(self, bot: Bot, chat_id: int) -> dict:
        try:
            me = await bot.get_me()
            username = me.username or 'Unknown'
            name = me.first_name or 'Unknown'
            
            try:
                member = await bot.get_chat_member(chat_id, me.id)
                is_member = member.status in ['member', 'administrator', 'creator']
                is_admin = member.status in ['administrator', 'creator']
                
                return {
                    'username': f"@{username}",
                    'name': name,
                    'is_member': is_member,
                    'is_admin': is_admin,
                    'status': member.status
                }
            except Exception as e:
                return {
                    'username': f"@{username}",
                    'name': name,
                    'is_member': False,
                    'is_admin': False,
                    'status': 'not_member',
                    'error': str(e)
                }
        except Exception as e:
            logger.error(f"Failed to check bot membership: {e}")
            return {
                'username': 'Unknown',
                'name': 'Unknown',
                'is_member': False,
                'is_admin': False,
                'status': 'error',
                'error': str(e)
            }
