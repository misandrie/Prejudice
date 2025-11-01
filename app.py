import discord
from discord.ext import commands
import yaml


class Prejudice(commands.Bot):
    def __init__(self):
        #                                WE LOVE YAML
        with open('config.yml', 'r', encoding='utf-8-sig') as f:
            self.config = yaml.safe_load(f)

        intents = discord.Intents.default()
        intents.members = True
        intents.presences = True

        super().__init__(command_prefix="//", intents=intents)

    async def on_ready(self):
        print(f"Reincarnated as {self.user}")

    def _fashion_violation(self, user: discord.User | discord.Member):
        for group in self.config['sku_groups']:
            skus = set(group['skus'])

            if user.avatar_decoration_sku_id in skus:
                return group
        return None

    async def _ban(self, member: discord.Member, reason: str):
        try:
            await member.ban(reason=reason, delete_message_seconds=0)
            print(f"Banned {member} in {member.guild.name}: {reason}")
        except Exception as e:
            print(f"Failed to ban {member}: {e}")

    async def on_member_update(self, before: discord.Member, after: discord.Member):
        group = self._fashion_violation(after)
        if group:
            await self._ban(after, group['ban_reason'])

    async def on_user_update(self, before: discord.User, after: discord.User):
        group = self._fashion_violation(after)

        if group:
            for guild in self.guilds:
                member = guild.get_member(after.id)
                if member:
                    await self._ban(member, group['ban_reason'])

    async def on_member_join(self, member: discord.Member):
        group = self._fashion_violation(member)

        if group:
            await self._ban(member, group['ban_reason'])


if __name__ == "__main__":
    bot = Prejudice()
    bot.run(bot.config['token'])
