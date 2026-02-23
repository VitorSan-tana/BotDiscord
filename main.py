import discord
import os
import yt_dlp
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import asyncio

## Variaveis para poder acessar .env 
load_dotenv()
token = os.getenv('DISCORD_TOKEN')




async def search_ytdlp_async(query, ydl_opts):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: _extract(query, ydl_opts))

def _extract (query, ydl_opts):
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(query, download= False)

## Permissões para bot ler mensagens
intents = discord.Intents.all()
intents.message_content = True

bot = commands.Bot(command_prefix=".", intents=intents)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print("Bot Conectado com sucesso")

@bot.event
async def on_message(msg):
    print (msg.guild.id)
    
@bot.tree.command (name="play", description="Tocar uma música ou adicionar a fila")
@app_commands.describe(song_query="Search Query")
async def play (interaction: discord.Interaction, song_query: str):
    await interaction.response.defer()
    canal_voz = interaction.user.voice.channel

    if canal_voz is None:
        await interaction.followup.send("Você precisa estar em um canal de voz.")
        return

    cliente_voz = interaction.guild.voice_client 

    if cliente_voz is None:
        cliente_voz = await canal_voz.connect()
    elif cliente_voz != cliente_voz.channel:
        await cliente_voz.move_to(canal_voz)
    
    ydl_options = {
        "format": "bestaudio[abr<=96]/bestaudio",
        "noplaylist": True,
        "youtube_include_dash_manifest": False,
        "youtube_include_his_manifest": False,
    }

    query = "ytsearch1: " + song_query
    resultado = await search_ytdlp_async(query, ydl_options)
    musicas = resultado.get("entries", [])

    if musicas is None:
        await interaction.followup.send("Não foram encontrados resultados para essa busca")
        return
    
    primeira_track = musicas[0]
    audio_url = primeira_track["url"]
    titulo = primeira_track.get("title", "Sem Titulo") 

    ffmpeg_opcoes = {
        "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
        "options": "-vn -c:a libopus -b:a 96k",
    }

    source = discord.FFmpegOpusAudio(audio_url, **ffmpeg_opcoes, executable="bin\\ffmpeg\\ffmpeg.exe")
    cliente_voz.play(source)


bot.run(token)