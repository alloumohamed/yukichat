# Yuki Bot API

New here? Start with [How to create a bot](README.md).

Write a program, run it on your own computer or server, and it answers in Yuki. The API works like the Telegram Bot API.

## 1. Create a bot

In Yuki, open Settings, Bots, Create a bot. The Yuki team allows every new bot first; until then the API answers with error 403. An allowed bot keeps working when you change its name, photo or description. If it is public, only its place in the public list waits for the team again.

The bot has a **token** like `123:AbC...`. The token is the key to your bot, so keep it private. If someone else sees it, tap "New token" and the old one stops working.

### A bot without a program

You do not have to write code. Open your bot in Settings, Bots, and tap **Automatic answers**. "When someone writes *price*, send this": a text, a photo and buttons. The Yuki server answers, so you need no computer that runs all day.

- **Words:** `price, how much` answers when one of them is in the message. "Only this exact text" is stricter. `/menu` makes a command, and it shows in the list of commands.
- **Everything else:** one answer for messages that fit nothing. In groups it is used only when someone mentions the bot, and not while a program of yours is running.
- **Buttons:** open another answer (a text changes in place, like the pages of a menu), open a link, or copy a text.
- **Look:** `*bold*`, `_italic_`, `~crossed out~`, `||hidden||` and `[words](https://example.com)`.
- Up to 50 answers. If you also run a program, messages that got an automatic answer do not reach it.

"Post" and "Send message" on the same page publish a post or write to all chats of the bot.

## 2. Your first bot

Download `yuki-bot.js` for Node.js 18 or newer:

[bot/yuki-bot.js](bot/yuki-bot.js)

Put this in `bot.js` in the same folder:

```js
const YukiBot = require('./yuki-bot');
const { btn, link, copy, pager, file } = YukiBot;

const bot = new YukiBot({
  token: 'YOUR-TOKEN',
  server: 'https://YOUR-SERVER#KEY',
});

bot.command('start', (msg) => msg.reply(`Hi ${msg.from.first_name}!`));

bot.command('color', (msg) => msg.reply('Pick one:', [[btn('Blue', 'blue'), btn('Red', 'red')]]));

bot.onButton((data) => `You picked ${data}`);
bot.onMessage((msg) => { if (msg.forMe) return msg.reply(`You said: ${msg.text}`); });

bot.start();
```

The app shows the server address under **Token and guide**. It is also the line in [backend.txt](backend.txt). Copy all of it, also the part after `#` when there is one.

Start it:

```
node bot.js
```

Open your bot in Yuki and tap Start.

`msg.forMe` is false when people only talk to each other in a group, so the bot does not answer everything.

## Python

Download `yuki_bot.py` for Python 3.8 or newer:

[bot/yuki_bot.py](bot/yuki_bot.py)

```python
from yuki_bot import YukiBot, File, btn, link, copy, pager

bot = YukiBot("YOUR-TOKEN", "https://YOUR-SERVER#KEY")

@bot.command("start")
def start(msg, args):
    msg.reply("Hi!")

@bot.command("color")
def color(msg, args):
    msg.reply("Pick one:", [[btn("Blue", "blue"), btn("Red", "red")]])

@bot.button
def picked(data, tap):
    return "You picked " + data

@bot.message
def echo(msg):
    if msg.for_me: msg.reply("You said: " + msg.text)

bot.start()
```

## Buttons

Buttons sit under a message. Give a list of rows, and each row is a list of buttons:

```js
bot.command('menu', (msg) => msg.reply('What do you need?', [
  [btn('Prices', 'prices'), btn('Order', 'order', 'success')],
  [link('Website', 'https://example.com')],
  [copy('Copy the code', 'YUKI5')],
]));
```

```python
@bot.command("menu")
def menu(msg, args):
    msg.reply("What do you need?", [
        [btn("Prices", "prices"), btn("Order", "order", "success")],
        [link("Website", "https://example.com")],
        [copy("Copy the code", "YUKI5")],
    ])
```

- `btn(text, data, style)` tells your bot something. `data` has up to 64 bytes.
- `link(text, url, style)` opens a link. Your bot has nothing to do.
- `copy(text, what, style)` copies a text, up to 256 letters.
- `style` is `primary` (blue), `success` (green) or `danger` (red). Leave it out for a normal button.
- Up to 20 rows, and up to 8 buttons in a row. Two or three in a row are easy to read.

### Taps

`onButton` gets every tap. Return a text to show it for a moment:

```js
bot.onButton((data) => (data === 'order' ? 'Order sent!' : 'Not ready yet'));
```

For more buttons, give each group its own name. The part after `:` is the value:

```js
bot.command('buy', (msg) => msg.reply('How many?', [[btn('1', 'buy:1'), btn('2', 'buy:2'), btn('5', 'buy:5')]]));
bot.onTap('buy', async (tap, count) => {
  await tap.edit(`You take ${count}. Thank you, ${tap.from.first_name}!`);
});
```

```python
@bot.command("buy")
def buy(msg, args):
    msg.reply("How many?", [[btn("1", "buy:1"), btn("2", "buy:2"), btn("5", "buy:5")]])

@bot.tap("buy")
def bought(tap, count):
    tap.edit("You take " + count + ". Thank you, " + tap["from"]["first_name"] + "!")
```

What you can do with a tap:

- `tap.edit(text, buttons)` changes the message
- `tap.buttons(rows)` changes only the buttons. The message does not say "Edited"
- `tap.media({ photo, caption }, buttons)`, in Python `tap.media(buttons, photo=..., caption=...)`, puts another photo, video or file in the same message
- `tap.reply(text, buttons)` writes a new message
- `tap.delete()` deletes the message

**An edit without buttons takes the buttons away.** Give them again when they should stay.

### A menu with pages

The whole menu stays in one message. `pager` makes the row with ‹ 2 / 5 › for you:

```js
const items = ['Apples', 'Bananas', 'Cherries', 'Dates', 'Figs', 'Grapes', 'Kiwis'];
const PER_PAGE = 3, pages = Math.ceil(items.length / PER_PAGE);
const shopText = (page) => items.slice(page * PER_PAGE, (page + 1) * PER_PAGE).join('\n');

bot.command('shop', (msg) => msg.reply(shopText(0), [pager('shop', 0, pages)]));
bot.onTap('shop', (tap, page) => tap.edit(shopText(Number(page)), [pager('shop', Number(page), pages)]));
```

```python
items = ["Apples", "Bananas", "Cherries", "Dates", "Figs", "Grapes", "Kiwis"]
PER_PAGE = 3
pages = -(-len(items) // PER_PAGE)

def shop_text(page): return "\n".join(items[page * PER_PAGE:(page + 1) * PER_PAGE])

@bot.command("shop")
def shop(msg, args):
    msg.reply(shop_text(0), [pager("shop", 0, pages)])

@bot.tap("shop")
def shop_page(tap, page):
    tap.edit(shop_text(int(page)), [pager("shop", int(page), pages)])
```

### A menu with a way back

```js
const home = [[btn('Settings', 'go:settings'), btn('Help', 'go:help')]];
bot.command('home', (msg) => msg.reply('Home', home));
bot.onTap('go', (tap, where) => {
  if (where === 'settings') return tap.edit('Settings', [[btn('Sound on', 'sound:on'), btn('Sound off', 'sound:off')], [btn('‹ Back', 'go:home')]]);
  if (where === 'help') return tap.edit('Write /home to start', [[btn('‹ Back', 'go:home')]]);
  return tap.edit('Home', home);
});

// A switch: only the button changes
bot.onTap('sound', async (tap, on) => {
  await tap.buttons([[btn(on === 'on' ? '✓ Sound on' : 'Sound on', 'sound:on'), btn(on === 'off' ? '✓ Sound off' : 'Sound off', 'sound:off')], [btn('‹ Back', 'go:home')]]);
  return 'Saved';
});
```

### Buttons without a library

They come in `reply_markup` as `inline_keyboard`, like in Telegram:

```
curl -H "Content-Type: application/json" -d '{"chat_id":5,"text":"Where to?","reply_markup":{"inline_keyboard":[[{"text":"Open website","url":"https://example.com"},{"text":"Yes","callback_data":"yes","style":"success"},{"text":"Copy","copy_text":{"text":"YUKI5"}}]]}}' "https://YOUR-SERVER/bot<token>/sendMessage"
```

Change them with `editMessageText`, `editMessageCaption`, `editMessageMedia` or `editMessageReplyMarkup`. Answer every tap with `answerCallbackQuery`, also without a text, so the circle on the button stops. The libraries do that for you. `web_app` and `login_url` from Telegram bots open their `url` as a normal link.

### Links that work

- `https://example.com/page` or `http://example.com/page`: opens in the browser, or in the app that belongs to the page
- `example.com`: the same as `https://example.com`
- `yuki://user/kai`: the profile of @kai in Yuki. `tg://user?id=5` opens a profile by its id
- `yuki://post/12` and `yuki://join/CODE`: a post, or an invite to a group
- `mailto:hello@example.com` and `tel:+123456789`: starts an email, or fills in a phone number

Other links are refused with `inline keyboard button URL '...' is invalid`. A link can have up to 2048 characters.

## Buttons under the text field

These show where people write. A tap sends the text of the button like a normal message, so your bot gets it in `onMessage`:

```js
bot.command('drink', (msg) => msg.reply('What would you like?', { keyboard: { rows: [['Tea', 'Coffee'], ['Nothing']], once: true, hint: 'Choose a drink' } }));
bot.command('hide', (msg) => msg.reply('Buttons are gone', { keyboard: null }));
```

```python
@bot.command("drink")
def drink(msg, args):
    msg.reply("What would you like?", keyboard={"rows": [["Tea", "Coffee"], ["Nothing"]], "once": True, "hint": "Choose a drink"})

@bot.command("hide")
def hide(msg, args):
    msg.reply("Buttons are gone", keyboard=None)
```

They stay until you send others or take them away. With `once` they go away after a tap. In a group everyone sees them. Without a library it is `reply_markup` with `keyboard`, `one_time_keyboard` and `input_field_placeholder`, or `remove_keyboard`. Buttons that ask for a phone number or a place are sent as normal text here.

## Bold, links and hidden words

```js
bot.command('look', (msg) => msg.reply('*Bold*, _italic_, `code`, ~old~, ||hidden|| and [a link](https://example.com)', { markdown: true }));
bot.command('look2', (msg) => msg.reply('<b>Bold</b>, <i>italic</i> and <a href="https://example.com">a link</a>', { html: true }));
```

```python
@bot.command("look")
def look(msg, args):
    msg.reply("*Bold*, _italic_, `code`, ~old~, ||hidden|| and [a link](https://example.com)", markdown=True)
```

With `markdown: true` (`parse_mode` `MarkdownV2`):

- `*bold*`, `_italic_`, `__underlined__`, `~crossed out~`
- `||hidden until a tap||`
- one ` before and after for code, three for a block of code
- a line that starts with `>` is a quote
- `[words](https://example.com)` is a link

With `html: true` (`parse_mode` `HTML`): `<b>`, `<i>`, `<u>`, `<s>`, `<code>`, `<pre>`, `<blockquote>`, `<tg-spoiler>` for hidden words, and `<a href="https://example.com">words</a>`.

- It works for messages, captions and edits. Without a library use `parse_mode`, or `entities` and `caption_entities` like in Telegram.
- A mark without an end stays in the text, so a single `*` never breaks a message. Put `\` before a mark to show it.
- When you put words of other people in a text with marks, `\` or `&lt;` keeps them from changing the look.
- Up to 100 marks in a message. Phones with Yuki 1.9.8 or older show the words without the look and without links behind words.

## 3. Send photos, videos, music and files

Give each one a file from your disk, an https link, or the `file_id` of something you already sent or got.

```js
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

**The same file again:** keep the `file_id` from the answer and send that. It is much faster, and the file is stored only once.

```js
let cat;
bot.command('cat', async (msg) => {
  const sent = await bot.sendPhoto(msg.chat.id, cat || file('cat.jpg'));
  cat = sent.photo[0].file_id;
});
```

**Another photo in the same message:**

```js
bot.command('gallery', (msg) => bot.sendPhoto(msg.chat.id, file('one.jpg'), { caption: '1 of 2', buttons: [[btn('Next', 'pic:two')]] }));
bot.onTap('pic', (tap, name) => tap.media({ photo: file(`${name}.jpg`), caption: name }, [[btn('Next', name === 'two' ? 'pic:one' : 'pic:two')]]));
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

## 5. Bots in groups

Add the bot to your group. **It hears everything that happens there and can write, without being an admin.** People in the group can see that a bot is there. Messages that are for another bot (`/start@other_bot`) do not reach yours.

An admin is needed only for this. Open the members of the group and make the bot an admin when it should:

- remove people, or delete the messages of others
- add people (`bot.add`) and make invite links (`bot.inviteLink`)
- change the name or the photo of the group, or make other people admins

```js
// Write in a group only when someone means the bot
bot.onMessage((msg) => {
  if (!msg.forMe) return;                       // people talk to each other
  return msg.reply('Yes?');
});

// Everything else that happens
bot.on('message_reaction', (e) => console.log(e.user.first_name, e.new_reaction[0]?.emoji));
bot.on('edited_message', (msg) => console.log('Edited:', msg.text));
bot.on('poll_answer', (vote) => console.log(vote.user.first_name, vote.option_ids));
bot.on('my_chat_member', (e) => console.log('In', e.chat.title, 'I am now', e.new_chat_member.status));
```

```python
@bot.on("message_reaction")
def reacted(e):
    print(e["user"]["first_name"], e["new_reaction"])
```

Commands for a group:

```js
// Reply to someone's message with /kick
bot.command('kick', async (msg) => {
  if (msg.chat.type !== 'group') return msg.reply('This works in groups');
  if (!await bot.isAdmin(msg.chat.id, msg.from.id)) return msg.reply('Only admins can do this');
  const who = msg.reply_to_message?.from;
  if (!who) return msg.reply('Reply to a message of the person');
  await bot.kick(msg.chat.id, who.id);
});

// Reply with /mute 30 for 30 minutes, /mute until /unmute, and /log for what the admins deleted
bot.command('mute', async (msg, args) => {
  if (msg.chat.type !== 'group' || !await bot.isAdmin(msg.chat.id, msg.from.id)) return;
  const who = msg.reply_to_message?.from; if (who) await bot.mute(msg.chat.id, who.id, Number(args[0]) || 0);
});
bot.command('log', async (msg) => {
  if (msg.chat.type !== 'group' || !await bot.isAdmin(msg.chat.id, msg.from.id)) return;
  const l = await bot.log(msg.chat.id, 'deleted'); return msg.reply(l.map((x) => x.text).join('\n') || 'Nothing was deleted');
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

// Bring someone in who has written to the bot, or send them a link
bot.command('invite', async (msg) => msg.reply(await bot.inviteLink(msg.chat.id)));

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
    bot.kick(chat, who["id"])   # or bot.mute(chat, who["id"], 30), bot.unmute(chat, who["id"]), bot.log(chat)

@bot.join
def hello(user, msg):
    msg.reply("Welcome " + user["first_name"] + "!")
```

A bot cannot remove the group creator or another admin. Someone who was removed can be added again by a member.

## 6. More things to do

```js
// No sound on the phones
bot.command('quiet', (msg) => msg.reply('Good night', { silent: true }));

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

Updates wait for 24 hours, at most 1000 per bot. When your program has not asked for 10 minutes, normal talk in groups is not kept for it, only what is meant for your bot. An update has one of these:

- `message`: someone wrote. It has `message_id`, `from`, `chat`, `date` and `text`, or `photo`, `video`, `voice`, `document`, `sticker`, `location`, `poll`, and `caption` when there is one. `reply_to_message` is the message they answered. `new_chat_members`, `left_chat_member`, `new_chat_title`, `new_chat_photo`, `delete_chat_photo` and `pinned_message` tell what happened in a group.
- `edited_message`: someone changed a message
- `callback_query`: someone tapped a button. It has `id`, `from`, `message` and `data`.
- `message_reaction`: someone reacted. It has `chat`, `message_id`, `user`, `old_reaction` and `new_reaction`
- `poll_answer`: someone voted. It has `poll_id`, `user` and `option_ids`, counted from 0
- `my_chat_member`: your bot was added, removed, or made an admin

With `allowed_updates` you get only the kinds you want.

`chat.id` is positive in private chats and negative in groups. A bot cannot write to a person first: the person has to open the chat.

In channels (`chat.type` is `channel`) a program can write only when the bot is an admin there. "Send message" in the app also reaches channels where it is not.

## 10. All methods

**Messages**

- `sendMessage`: `chat_id`, `text`, `parse_mode` or `entities`, `reply_markup`, `reply_parameters`
- `editMessageText`, `editMessageCaption`, `editMessageReplyMarkup`: `chat_id`, `message_id` and the new `text`, `caption` or `reply_markup`
- `editMessageMedia`: `chat_id`, `message_id`, `media` like `{"type":"photo","media":"attach://new","caption":"Hi"}`, `reply_markup`. The file is then in the field `new`; a link or a `file_id` works too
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

All of them need `chat_id`, and can have `reply_markup`, `parse_mode`, `disable_notification` (arrives without a sound) and `reply_parameters` like `{"message_id":12}`. `sendMediaGroup` and `sendPoll` have no buttons.

**Groups**

- `banChatMember` (or `kickChatMember`): `chat_id`, `user_id`. Removes a person. Admin only
- `restrictChatMember`: `chat_id`, `user_id`, `permissions` like `{"can_send_messages":false}`, `until_date` in seconds since 1970. Mutes a member; `true` lets them write again. Without `until_date`, or with one under 30 seconds or over 366 days away, it stays until it is taken back. Admins can not be muted. Admin only
- `getChatLog`: `chat_id`, `type` (`deleted`, `people` or `settings`, nothing for all), `limit` up to 100, `before` (an `id` from the list). Only in Yuki. What happened in the group in the last 2 days, the newest first: `id`, `date`, `type`, `text`, `from`, `user`, and for a deleted message `message` with its `kind` and `text`. Admin only
- `unbanChatMember`: does nothing, because nobody is banned for good
- `addChatMember`: `chat_id`, `user_id`. Only in Yuki. Adds someone who has written to the bot. Private accounts and people who were removed before can only join with a link. Admin only
- `exportChatInviteLink`, `createChatInviteLink`: `chat_id`. Both give the one link of the group. Admin only
- `promoteChatMember`: `chat_id`, `user_id`, and `can_manage_chat` = true for an admin, false for a normal member. Admin only
- `setChatTitle`: `chat_id`, `title`. Admin only
- `setChatPhoto`: `chat_id`, `photo`. Admin only
- `deleteChatPhoto`: `chat_id`. Admin only
- `getChat`, `getChatMemberCount`, `getChatAdministrators`: `chat_id`
- `getChatMember`: `chat_id`, `user_id`. `status` is `creator`, `administrator`, `member`, `restricted` (muted, with `until_date`, 0 for no end) or `left`. Someone who shares no chat with your bot is `user not found`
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

**Buttons:** `reply_markup` with `inline_keyboard`, a list of rows. A button has `text`, one of `callback_data` (up to 64 bytes), `url` or `copy_text`, and `style` if you like. Or `keyboard` and `remove_keyboard` for the buttons under the text field. More under "Buttons".

## 11. Telegram libraries

Many Telegram libraries work when you change their server address to `https://YOUR-SERVER`, for example `telegram.apiRoot` in Telegraf. With a fingerprint address, use the two libraries above instead.

Not available: payments, inline mode, group descriptions, pinning messages, muting people, and buttons that ask for a phone number or a place.

## 12. When something does not work

- `Unauthorized`: the token is wrong or an old one
- `bot can't initiate conversation with a user`: the person has to open the bot and tap Start first
- `not enough rights`: make the bot an admin in the group
- `there is no photo in the request`: the file, link or `file_id` is missing
- `inline keyboard button URL '...' is invalid`: write the whole link, like `https://example.com/page`
- A link button does nothing: update the app. Before Yuki 1.9.4 it opened only `https://` links
- `terminated by other getUpdates request`: the program runs twice
- `BUTTON_TYPE_INVALID`: a button needs `callback_data`, `url` or `copy_text`
- `message is not modified`: the text and the buttons are the same as before. The libraries ignore this
- The buttons disappeared after an edit: give them again with the new text
- The bot answers everything in a group: check `msg.forMe` (Python: `msg.for_me`) first
- Something else: open the bot in Settings, Bots. The page shows if your program is running and the last error

## 13. Limits

- About 100 requests per second (`botRequestsPerSecond` in `config.json` of the server). On error 429, wait `retry_after` seconds and send it again. The two libraries do this by themselves.
- Text up to 4096 characters, captions up to 1024.
- Videos and voice messages are deleted from the server and files after 10 minutes.
- Public bots appear in the bot list after the Yuki team approved them. After a change they wait for the list again, but keep working.
