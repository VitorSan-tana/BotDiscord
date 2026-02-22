import discord
import os
from dotenv import load_dotenv

token = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.all()
intents.message_content = True
bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print("Bot Conectado com sucesso")


bot.run(token)