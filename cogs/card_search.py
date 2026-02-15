import discord
from discord import app_commands
from discord.ext import commands

from services.llm import chat

SYSTEM_PROMPT = (
    "あなたは遊戯王カード情報に詳しいアシスタントです。"
    "ユーザーが指定したカード名について、カード名・カードタイプ・効果テキスト・"
    "ATK/DEF・レベル/ランク・属性・種族などの情報をできるだけ正確に回答してください。"
    "日本語で回答してください。"
)


class CardSearch(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="card", description="カード名で遊戯王カード情報をLLMに質問します")
    @app_commands.describe(name="質問するカード名")
    async def card(self, interaction: discord.Interaction, name: str):
        await interaction.response.defer()

        answer = await chat(SYSTEM_PROMPT, f"「{name}」というカードについて教えてください。")

        embed = discord.Embed(
            title=f"カード情報: {name}",
            description=answer[:4096],
            color=discord.Color.gold(),
        )
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(CardSearch(bot))
