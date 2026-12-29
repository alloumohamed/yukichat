# Your first Yuki bot. Put your own token and server address in here, then run: python3 bot.py
import os
from yuki_bot import YukiBot, btn

bot = YukiBot(os.environ.get("BOT_TOKEN", "YOUR-TOKEN"), os.environ.get("YUKI_SERVER", "https://YOUR-SERVER#KEY"))

@bot.command("start")
def start(msg, args):
    msg.reply("Hi " + msg["from"]["first_name"] + "! Pick a color:", [[btn("Blue", "color:blue"), btn("Red", "color:red")]])

@bot.tap("color")
def color(tap, name):
    tap.edit("You picked " + name)

# In a group, answer only when someone means the bot
@bot.message
def echo(msg):
    if msg.for_me: msg.reply("You said: " + (msg.get("text") or "something without words"))

bot.start()
