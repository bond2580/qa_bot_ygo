import discord
from discord import app_commands
from discord.ext import commands

from services.llm import chat

SYSTEM_PROMPT = (
    "あなたは遊戯王オフィシャルカードゲームのルールに精通した専門家です。"
    "ユーザーのルールに関する質問に対して、正確かつ分かりやすく日本語で回答してください。"
    "公式ルールブックやFAQに基づいた回答を心がけてください。"
)


class RuleQA(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="rule", description="遊戯王のルールについてLLMに質問します")
    @app_commands.describe(query="ルールに関する質問（例: チェーン、特殊召喚）")
    async def rule(self, interaction: discord.Interaction, query: str):
        await interaction.response.defer()

        answer = await chat(SYSTEM_PROMPT, query)

        embed = discord.Embed(
            title=f"ルールQ&A: {query}",
            description=answer[:4096],
            color=discord.Color.green(),
        )
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(RuleQA(bot))
