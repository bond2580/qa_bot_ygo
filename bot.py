import asyncio
import discord
from discord.ext import commands

import config


intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.tree.command(name="help", description="Botの使い方を表示します")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="遊戯王ルールBot ヘルプ",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="/card <カード名>",
        value="カード名をLLMに質問し、カード情報を表示します。例: `/card ブルーアイズ`",
        inline=False,
    )
    embed.add_field(
        name="/rule <質問>",
        value="遊戯王のルールについてLLMに質問します。例: `/rule チェーンの処理順序`",
        inline=False,
    )
    embed.add_field(
        name="/help",
        value="このヘルプメッセージを表示します。",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


async def main():
    async with bot:
        await bot.load_extension("cogs.card_search")
        await bot.load_extension("cogs.rule_qa")
        await bot.start(config.DISCORD_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
