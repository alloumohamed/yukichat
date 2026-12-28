# Your first Yuki bot. Put your own token and server address in here, then run: python3 bot.py
import os
from yuki_bot import YukiBot

bot = YukiBot(os.environ.get("BOT_TOKEN", "YOUR-TOKEN"), os.environ.get("YUKI_SERVER", "https://YOUR-SERVER#KEY"))

@bot.command("start")
def start(msg, args):
    msg.reply("Hi!")

@bot.message
def echo(msg):
    msg.reply("You said: " + msg.text)

bot.start()
