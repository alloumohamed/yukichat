# Yuki

A chat app for Android with groups, channels, posts, stories and your own bots.

**Get the app:** download the newest `Yuki@….apk` from the list of files above and open it on your phone (Android 8 or newer). After that, the app offers new versions by itself.

**Add things to the shop** (bubbles, frames, stickers, game looks): see the [shop guide](shop/README.md). Making them with an AI? Give it [shop/AI.md](shop/AI.md).

# How to create a bot

A bot is a small program you write. It can answer messages, show buttons, send photos and look after groups. It works like a Telegram bot.

## 1. Create it in the app

1. Open **Settings**, **Bots**, and tap **Create a bot**.
2. Give it a name and, if you like, a username that ends with `bot`, such as `weather_bot`.
3. Tap **Create**. The Yuki team checks every new bot first. You get a notification when it is allowed.

**No programming?** You can stop here. Open your bot in **Settings**, **Bots**:

- **Automatic answers**: "When someone writes *price*, send this", with a text, a photo and buttons. The Yuki server answers, so no computer of yours has to run.
- **Post** publishes a post in the name of the bot.
- **Send message** writes to the chats it is in.

## 2. Get the token

1. Open your bot in **Settings**, **Bots** and tap **Token and guide**.
2. Copy the **Token**. It is shown only once.
3. Copy the **Server address** on the same page. Copy all of it, also the part after `#`.

> **Keep the token private.** Whoever has it controls your bot. Never put it on GitHub or in a chat. If someone saw it, tap **New token** and the old one stops working.

## 3. Write the program

Pick one language and put both files in the same folder on your computer or server.

| Language | You need | Files |
| --- | --- | --- |
| JavaScript | Node.js 18 or newer | [bot.js](bot/bot.js) and [yuki-bot.js](bot/yuki-bot.js) |
| Python | Python 3.8 or newer | [bot.py](bot/bot.py) and [yuki_bot.py](bot/yuki_bot.py) |

Open `bot.js` or `bot.py` and replace `YOUR-TOKEN` and `https://YOUR-SERVER#KEY` with what you copied. There is nothing else to install.

## 4. Start it

JavaScript:

```bash
node bot.js
```

Python:

```bash
python3 bot.py
```

Open your bot in Yuki and tap **Start**. It says hi and shows two buttons, and it repeats what you write.

## 5. Keep it running

The bot answers only while your program runs. Any computer, VPS or bot host works, and you do not need to open a port. On a Linux server you can use [pm2](https://pm2.keymetrics.io):

```bash
npm install -g pm2
```

```bash
pm2 start bot.js
```

## 6. Use it in a group

Add the bot to your group. It gets every message there and can write, **without being an admin**. The example answers in a group only when someone means the bot: a command, a mention or a reply to it.

Make the bot an admin (open the members of the group) only if it should remove or add people, delete the messages of others, make invite links, or change the name or photo of the group.

## More

**[Full bot guide](BOT-API.md)**: buttons and menus with pages, bold text and links, photos, videos, files, polls, group tools, every method, limits, and help when something does not work.

**Made a bot before?** Download [yuki-bot.js](bot/yuki-bot.js) or [yuki_bot.py](bot/yuki_bot.py) again to use the new buttons, menus and text styles. Your own `bot.js` or `bot.py` stays as it is.
