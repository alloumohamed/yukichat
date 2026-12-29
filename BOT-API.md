# Yuki Bot API

New here? Start with [How to create a bot](README.md).

Write a program, run it on your own computer or server, and it answers in Yuki. The API works like the Telegram Bot API.

## 1. Create a bot

In Yuki, open Settings, Bots, Create a bot. The Yuki team allows every new bot first; until then the API answers with error 403. Without any program you can already post and send messages with an allowed bot right in the app.

The bot has a **token** like `123:AbC...`. The token is the key to your bot, so keep it private. If someone else sees it, tap "New token" and the old one stops working.

## 2. Your first bot

Download `yuki-bot.js` for Node.js 18 or newer:

[bot/yuki-bot.js](bot/yuki-bot.js)

Put this in `bot.js` in the same folder:

```js
const YukiBot = require('./yuki-bot');

const bot = new YukiBot({
  token: 'YOUR-TOKEN',
  server: 'https://YOUR-SERVER#KEY',
});

bot.command('start', (msg) => msg.reply(`Hi ${msg.from.first_name}!`));

bot.command('color', (msg) => msg.reply('Pick one:', {
  reply_markup: { inline_keyboard: [[
    { text: 'Blue', callback_data: 'blue' },
    { text: 'Red', callback_data: 'red' },
  ]] },
}));

bot.onButton((data) => `You picked ${data}`);
bot.onMessage((msg) => msg.reply(`You said: ${msg.text}`));

bot.start();
```

The app shows the server address under **Token and guide**. It is also the line in [backend.txt](backend.txt). Copy all of it, also the part after `#` when there is one.

Start it:

```
node bot.js
```

Open your bot in Yuki and tap Start.

## Python

Download `yuki_bot.py` for Python 3.8 or newer:

[bot/yuki_bot.py](bot/yuki_bot.py)

```python
from yuki_bot import YukiBot

bot = YukiBot("YOUR-TOKEN", "https://YOUR-SERVER#KEY")

@bot.command("start")
def start(msg, args):
    msg.reply("Hi!")

@bot.message
def echo(msg):
    msg.reply("You said: " + msg.text)

bot.start()
```

## Buttons and links

Buttons sit under a message, like in Telegram. They come in `reply_markup` as `inline_keyboard`: a list of rows, and each row is a list of buttons.

**A button that opens a link** has `url`. One tap opens the page, and your bot has nothing to do:

```js
bot.command('links', (msg) => msg.reply('Where to?', {
  reply_markup: { inline_keyboard: [
    [{ text: 'Open website', url: 'https://example.com' }],
    [{ text: 'Email us', url: 'mailto:hello@example.com' }, { text: 'My profile', url: 'yuki://user/kai' }],
  ] },
}));
```

```python
@bot.command("links")
def links(msg, args):
    msg.reply("Where to?", reply_markup={"inline_keyboard": [
        [{"text": "Open website", "url": "https://example.com"}],
        [{"text": "Email us", "url": "mailto:hello@example.com"}, {"text": "My profile", "url": "yuki://user/kai"}],
    ]})
```

Without a library:

```
curl -H "Content-Type: application/json" -d '{"chat_id":5,"text":"Where to?","reply_markup":{"inline_keyboard":[[{"text":"Open website","url":"https://example.com"}]]}}' "https://YOUR-SERVER/bot<token>/sendMessage"
```

These links work in `url`:

- `https://example.com/page` or `http://example.com/page`: opens in the browser, or in the app that belongs to the page
- `example.com`: the same as `https://example.com`
- `yuki://user/kai`: the profile of @kai in Yuki. `tg://user?id=5` opens a profile by its id
- `yuki://post/12` and `yuki://join/CODE`: a post, or an invite to a group
- `mailto:hello@example.com` and `tel:+123456789`: starts an email, or fills in a phone number

Other links are refused with `inline keyboard button URL '...' is invalid`. A link can have up to 2048 characters. Buttons with a link show a small arrow, and holding one copies the link.

**A button that tells your bot something** has `callback_data`, up to 64 bytes. The tap arrives as `callback_query`, and `bot.onButton` gets it:

```js
bot.command('menu', (msg) => msg.reply('Hungry?', {
  reply_markup: { inline_keyboard: [
    [{ text: 'Yes', callback_data: 'yes' }, { text: 'No', callback_data: 'no' }],
    [{ text: 'See the menu', url: 'https://example.com/menu' }],
  ] },
}));
bot.onButton((data) => (data === 'yes' ? 'Coming up!' : 'Maybe later'));
```

- A button has either `url` or `callback_data`, not both. A tap on a link button does not reach your bot.
- Up to 20 rows, and up to 8 buttons in a row. Two or three in a row are easy to read.
- `web_app` and `login_url` from Telegram bots open their `url` as a normal link.
- Change the buttons later with `editMessageReplyMarkup`. Without `reply_markup` they disappear.
- Links in the text can be tapped too: just write `https://example.com`. With `parse_mode`, `<a href="https://example.com">Website</a>` and `[Website](https://example.com)` become `Website: https://example.com`.

## 3. Send photos, videos, music and files

Give each one a file from your disk, an https link, or the `file_id` of something you already sent or got.

```js
const { file } = YukiBot;

bot.command('photo', (msg) => bot.sendPhoto(msg.chat.id, file('cat.jpg'), { caption: 'My cat' }));
bot.command('video', (msg) => bot.sendVideo(msg.chat.id, file('party.mp4')));
bot.command('song', (msg) => bot.sendAudio(msg.chat.id, file('song.mp3'), { caption: 'My song' }));
bot.command('voice', (msg) => bot.sendVoice(msg.chat.id, file('hello.ogg')));
bot.command('file', (msg) => bot.sendDocument(msg.chat.id, file('notes.txt')));
bot.command('web', (msg) => bot.sendPhoto(msg.chat.id, 'https://example.com/cat.jpg'));
bot.command('place', (msg) => bot.sendLocation(msg.chat.id, 48.8584, 2.2945, { title: 'Eiffel Tower' }));

bot.command('album', (msg) => bot.sendAlbum(msg.chat.id, [
  { photo: file('one.jpg') },
  { photo: file('two.jpg'), caption: 'Our trip' },
]));
```

The same in Python:

```python
from yuki_bot import YukiBot, File

@bot.command("photo")
def photo(msg, args):
    bot.send_photo(msg["chat"]["id"], File.open("cat.jpg"), caption="My cat")

@bot.command("video")
def video(msg, args):
    bot.send_video(msg["chat"]["id"], File.open("party.mp4"))

@bot.command("song")
def song(msg, args):
    bot.send_audio(msg["chat"]["id"], File.open("song.mp3"))

@bot.command("file")
def notes(msg, args):
    bot.send_document(msg["chat"]["id"], File.open("notes.txt"))
```

Without a library:

```
curl -F chat_id=5 -F photo=@cat.jpg -F caption=Cat "https://YOUR-SERVER/bot<token>/sendPhoto"
```

- Photos: JPG, PNG, WebP or GIF
- Videos: MP4, WebM or 3GP
- Audio and voice: MP3, M4A, OGG or WAV. Both look like a voice message with a play button.
- Files: anything, for example apk, js, json, txt or zip

## 4. Get photos and files from people

```js
const fs = require('node:fs');

bot.onMessage(async (msg) => {
  if (msg.photo) {
    const data = await bot.download(msg.photo[0].file_id);
    fs.writeFileSync('photo.jpg', data);
    return msg.reply('Saved your photo');
  }
  if (msg.document) return msg.reply(`You sent ${msg.document.file_name}`);
  if (msg.voice) return msg.reply(`${msg.voice.duration} seconds of sound`);
});
```

Videos, voice messages and files are only on the server for a short time, so download them at once.

## 5. Look after a group

Add the bot to your group. Then open the members of the group and make the bot an admin. Only then it can remove people and delete the messages of others, and it gets every message.

```js
// Reply to someone's message with /kick
bot.command('kick', async (msg) => {
  if (msg.chat.type !== 'group') return msg.reply('This works in groups');
  if (!await bot.isAdmin(msg.chat.id, msg.from.id)) return msg.reply('Only admins can do this');
  const who = msg.reply_to_message?.from;
  if (!who) return msg.reply('Reply to a message of the person');
  await bot.kick(msg.chat.id, who.id);
});

// Say hello to new people
bot.onJoin((user, msg) => msg.reply(`Welcome ${user.first_name}!`));
bot.onLeave((user, msg) => msg.reply(`Bye ${user.first_name}`));

// Delete messages with links
bot.onMessage(async (msg) => {
  if (msg.chat.type === 'group' && /https?:/.test(msg.text || '') && !await bot.isAdmin(msg.chat.id, msg.from.id)) {
    await bot.delete(msg.chat.id, msg.message_id);
  }
});

// Ask the group
bot.command('vote', (msg) => bot.sendPoll(msg.chat.id, 'Where do we eat?', ['Pizza', 'Sushi']));
```

The same in Python:

```python
@bot.command("kick")
def kick(msg, args):
    chat = msg["chat"]["id"]
    if not bot.is_admin(chat, msg["from"]["id"]): return msg.reply("Only admins can do this")
    who = msg.get("reply_to_message", {}).get("from")
    if not who: return msg.reply("Reply to a message of the person")
    bot.kick(chat, who["id"])

@bot.join
def hello(user, msg):
    msg.reply("Welcome " + user["first_name"] + "!")
```

A bot cannot remove the group creator or another admin. Someone who was removed can be added again by a member.

## 6. More things to do

```js
// Change a message after a tap on a button
bot.onButton(async (data, tap) => {
  await bot.edit(tap.message.chat.id, tap.message.message_id, `You picked ${data}`);
  return 'Saved';
});

// React to a message and show "typing"
bot.command('love', (msg) => bot.react(msg.chat.id, msg.message_id, '❤️'));
bot.command('wait', async (msg) => {
  await bot.call('sendChatAction', { chat_id: msg.chat.id, action: 'typing' });
  setTimeout(() => msg.reply('Done!'), 3000);
});

// The list people see when they type /
bot.call('setMyCommands', { commands: [
  { command: 'photo', description: 'Get a photo' },
  { command: 'kick', description: 'Remove someone' },
] });
```

`bot.call(method, parameters)` runs every method of section 10. In Python it is `bot.call("method", name=value)`.

## 7. Keep it running

The bot answers only while your program runs. Any computer, VPS or bot host works. Your program connects to Yuki, so you do not need to open a port. On a Linux server, `pm2 start bot.js` keeps it running.

**Many people at once:** the libraries answer different chats at the same time, and the messages of one chat in their order. One slow answer does not hold up the others. Change how many with `parallel`: Node.js starts with 50 chats, Python with 16.

```js
const bot = new YukiBot({ token: 'YOUR-TOKEN', server: 'https://YOUR-SERVER#KEY', parallel: 100 });
```

```python
bot = YukiBot("YOUR-TOKEN", "https://YOUR-SERVER#KEY", parallel=32)
```

In Python every chat runs in its own thread. If your bot uses something that must stay in one thread, such as one shared `sqlite3` connection, open it inside the function or use `parallel=1`.

## 8. Any language

Send a request to this address. Parameters can be JSON, a form, or multipart for files:

```
https://YOUR-SERVER/bot<token>/<method>
```

```
curl -d chat_id=5 -d text=Hello "https://YOUR-SERVER/bot<token>/sendMessage"
```

An answer is `{"ok":true,"result":...}` or `{"ok":false,"error_code":400,"description":"..."}`.

If the server address ends with `#` and a fingerprint, the server uses its own key. The two libraries above check it by themselves. Other programs have to compare the SHA-256 of the server's public key with it.

## 9. Get messages

**getUpdates:** ask for new messages. `timeout` (up to 50 seconds) waits until something arrives. Send `offset` = the last `update_id` + 1, so you do not get the same message twice.

**setWebhook:** Yuki sends each update to your `https://` address (`url`). With `secret_token`, every request carries it in the header `X-Telegram-Bot-Api-Secret-Token`. Answer with status 200. `deleteWebhook` turns it off, `getWebhookInfo` shows the last error.

Updates wait for 24 hours, at most 1000 per bot. An update has one of these:

- `message`: someone wrote. It has `message_id`, `from`, `chat`, `date` and `text`, or `photo`, `video`, `voice`, `document`, `sticker`, `location`, and `caption` when there is one. `reply_to_message` is the message they answered. `new_chat_members` or `left_chat_member` tell that someone joined or left a group.
- `callback_query`: someone tapped a button. It has `id`, `from`, `message` and `data`.

`chat.id` is positive in private chats and negative in groups. In groups a bot gets only commands, messages that mention it, and replies to it. If a group admin makes the bot an admin, it gets every message. A bot cannot write first: the person has to open the chat.

In channels (`chat.type` is `channel`) only admins write, so a bot has to be an admin there.

## 10. All methods

**Messages**

- `sendMessage`: `chat_id`, `text`, `reply_markup`, `reply_parameters`
- `editMessageText`, `editMessageCaption`, `editMessageReplyMarkup`: `chat_id`, `message_id` and the new `text`, `caption` or `reply_markup`
- `deleteMessage`: `chat_id`, `message_id`. Your bot's own messages, and as a group admin all messages
- `deleteMessages`: `chat_id`, `message_ids`, up to 100
- `forwardMessage`, `copyMessage`: `chat_id`, `from_chat_id`, `message_id`. Both send a copy in the name of the bot. Messages of a private chat can not be forwarded
- `setMessageReaction`: `chat_id`, `message_id`, `reaction` like `[{"type":"emoji","emoji":"👍"}]`. An empty list takes it back
- `sendChatAction`: `chat_id`. Shows "typing"

**Photos, sound and more**

- `sendPhoto`: `photo`, `caption`
- `sendVideo`: `video`, `caption`, `duration`, `width`, `height`
- `sendAnimation`: `animation`, a GIF or a video
- `sendAudio`: `audio`, `caption`, `duration` in seconds. Leave it out and the server reads it from the file. The app shows the caption under the sound, and people can save the sound to their phone
- `sendVoice`: `voice`, `caption`, `duration`
- `sendDocument`: `document`, `caption`
- `sendMediaGroup`: `media`, a list of 2 to 10 like `[{"type":"photo","media":"attach://one"}]`. The file is then in the field `one`
- `sendSticker`: `sticker`, an id you got from a message
- `sendLocation`, `sendVenue`: `latitude`, `longitude`, `title`
- `sendPoll`: `question`, `options`, only in groups
- `getFile`: `file_id`. Then download from `https://YOUR-SERVER/file/bot<token>/<file_path>`

All of them need `chat_id`, and can have `reply_markup` and `reply_parameters` like `{"message_id":12}`. `sendMediaGroup` and `sendPoll` have no buttons.

**Groups**

- `banChatMember` (or `kickChatMember`): `chat_id`, `user_id`. Removes a person. Admin only
- `unbanChatMember`: does nothing, because nobody is banned for good
- `promoteChatMember`: `chat_id`, `user_id`, and `can_manage_chat` = true for an admin, false for a normal member. Admin only
- `setChatTitle`: `chat_id`, `title`. Admin only
- `setChatPhoto`: `chat_id`, `photo`. Admin only
- `deleteChatPhoto`: `chat_id`. Admin only
- `getChat`, `getChatMemberCount`, `getChatAdministrators`: `chat_id`
- `getChatMember`: `chat_id`, `user_id`. `status` is `creator`, `administrator`, `member` or `left`
- `leaveChat`: `chat_id`

**Your bot and people**

- `getMe`: your bot
- `setMyCommands`, `getMyCommands`, `deleteMyCommands`: the list people see when they type `/`
- `getUserProfilePhotos`: `user_id`, someone the bot shares a chat with
- `answerCallbackQuery`: `callback_query_id`, `text`, `show_alert`

**Updates**

- `getUpdates`: `offset`, `limit`, `timeout`, `allowed_updates`
- `setWebhook`: `url`, `secret_token`, `drop_pending_updates`
- `deleteWebhook`, `getWebhookInfo`

**Buttons:** `reply_markup` with `inline_keyboard`, a list of rows. A button has `text` and either `callback_data` (up to 64 bytes) or `url`. More under "Buttons and links".

## 11. Telegram libraries

Many Telegram libraries work when you change their server address to `https://YOUR-SERVER`, for example `telegram.apiRoot` in Telegraf. With a fingerprint address, use the two libraries above instead.

Not available: payments, inline mode, custom keyboards under the text field, invite links, pinned messages, muting people, and text formatting (marks from `HTML` and `MarkdownV2` are removed).

## 12. When something does not work

- `Unauthorized`: the token is wrong or an old one
- `bot can't initiate conversation with a user`: the person has to open the bot and tap Start first
- `not enough rights`: make the bot an admin in the group
- `there is no photo in the request`: the file, link or `file_id` is missing
- `inline keyboard button URL '...' is invalid`: write the whole link, like `https://example.com/page`
- A link button does nothing: update the app. Before Yuki 1.9.4 it opened only `https://` links
- `terminated by other getUpdates request`: the program runs twice
- The bot is quiet in a group: people have to write a command or mention it, or you make it an admin

## 13. Limits

- About 100 requests per second (`botRequestsPerSecond` in `config.json` of the server). On error 429, wait `retry_after` seconds and send it again. The two libraries do this by themselves.
- Text up to 4096 characters, captions up to 1024.
- Videos and voice messages are deleted from the server and files after 10 minutes.
- Public bots appear in the bot list after the Yuki team approved them.
