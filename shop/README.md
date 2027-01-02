# The Yuki shop

Everything in the shop is in this folder. Put a file here, and the new thing is in the shop after about ten minutes. Nobody has to update the app.

To see it at once: in the app open **Yuki team → Shop → Check now** (only for owners). The same page tells you in simple words when something is written wrong.

| Folder or file | What is in it |
| --- | --- |
| `items/` | One `.json` file for each thing. The folders inside are only for order. |
| `pictures/` | Your pictures: `.webp`, `.png` or `.jpg`, up to 400 KB each |
| `fonts/` | Fonts for names: `.ttf` or `.otf`, up to 600 KB each |
| `emoji/` | Emoji packs: `.ttf`, up to 16 MB each |
| `shop.json` | Sections, the banner and the featured things |
| `tools/preview.py` | Shows how a thing looks, without the app, and finds mistakes |
| `AI.md` | The same rules, written for an AI that makes things for you |

**Contents:** [Your first bubble](#your-first-bubble) · [See it without the app](#see-it-without-the-app) · [Let an AI make it](#let-an-ai-make-it) · [Every word](#what-every-thing-can-have) · [Take something away](#take-something-away) · [The kinds](#the-kinds) · [Examples to copy](#examples-to-copy) · [Pictures](#pictures-the-easy-way) · [Characters on bubbles](#characters-on-bubbles) · [Layers](#layers-the-full-way) · [When something is wrong](#when-something-is-wrong)

## Your first bubble

1. Put your pictures in `pictures/`, for example `scale.webp` and `horns.webp`.
2. Make the file `items/bubbles/dragon.json`:

```json
{
  "id": "bubble.dragon",
  "kind": "bubble",
  "name": "Dragon",
  "ar": "تنين",
  "price": 900,
  "colors": ["#7A1420", "#2A0A12"],
  "text": "#FFE9C7",
  "pattern": ["scale.webp"],
  "strength": 20,
  "top": "horns.webp",
  "test": true
}
```

3. `"test": true` shows it only to the Yuki team. When you like it, take that line away, and everyone can buy it.

The easiest way to make something new: copy a file that is here already, and change it. **Never change an `id` later**: people who bought the thing would lose it.

## See it without the app

You need Python 3.8 or newer. Once, install the picture library:

```bash
pip install pillow
```

Draw your thing:

```bash
python3 shop/tools/preview.py shop/items/bubbles/dragon.json
```

You get the picture `preview-bubble.dragon.png`: the bubble on a dark and on a light phone, with short and long messages, from you and from a friend. It also prints **mistakes** (the thing would not come into the shop, or a part is missing) and **hints** (it works, but it does not look good, like a picture that covers the words).

| Command | What it does |
| --- | --- |
| `… my.json -o out.png` | Another name for the picture |
| `… my.json --gif` | Also a small film of how it moves |
| `… --check` | Checks every file of the shop at once |

Nothing is sent anywhere, and the preview pictures do not belong in this folder. The ready-made `fx`, pool tables and cues are not drawn, the tool tells you then. `"test": true` in the real app is the last look.

## Let an AI make it

Give your AI this folder (or the link to this repo) and write something like:

> Read `shop/AI.md` and follow it. Make a bubble called "Panda" with the pictures that I put in `shop/pictures/panda/`. A character has to stand on the bubble. Show me the preview before you are done.

The AI writes the file, draws it with the tool, looks at the picture, and repairs it until there are no mistakes and hints.

## What every thing can have

| Word | What it does |
| --- | --- |
| `id` | The kind, a point and a short name: `bubble.dragon`. Small letters, numbers, `-` and `_` |
| `kind` | See the list below |
| `name`, `ar` | The name in English and in Arabic |
| `about`, `aboutAr` | A short text about it |
| `price` | Coins. Or write `"free": true` |
| `colors` | `["#FF0066", "#3300FF"]` |
| `order` | Small numbers come first |
| `in` | Also show it in this section of `shop.json`, like `"neon"` |
| `test` | `true`: only the Yuki team sees it |
| `new` | The label "New" until this day: `"2027-03-01"` |
| `sale` | `{ "price": 300, "until": "2027-02-01" }`, also with `"from"` |
| `from`, `until` | Only in the shop between these days. With an hour: `"2027-02-01 18:00"` (world time, UTC) |
| `limit` | Only so many can be sold: `100` |
| `level`, `streak` | Only for people with this level, or a streak of so many days |
| `who` | `"team"`: only the Yuki team. `"prize"`: nobody can buy it, owners give it away for free. `"list:vip"`: only some people. Their names are in `config.json` on your server, so nobody can read them here: `"shop": { "lists": { "vip": ["name1", "name2"] } }` |
| `note` | A note for yourself. Everyone can read it here on GitHub |

## Take something away

| You want | Do this |
| --- | --- |
| Gone for everyone, also for people who bought it | Delete its `.json` file |
| No longer for sale, but people keep it | Leave the file and write `"until": "2027-01-31"` with a day that is over |
| Only the team sees it | `"test": true` |

- After you delete a file, nobody has the thing on any more as soon as the server has looked at GitHub. Coins are **not** given back.
- Put the same file with the same `id` back, and everyone who had bought it has it again.
- Stickers that were sent already stay in the chats, even when their pack is deleted.
- A file with a **mistake** takes nothing away from anyone: the thing stays as it was until you repair the file. The same is true when GitHub cannot be reached.
- Delete the `.json` file first. Pictures that nothing uses any more can go too.

This needs server 1.9.29. On older servers people keep what they bought.

## The kinds

| Kind | Needs | Can have |
| --- | --- | --- |
| `bubble` | 1 colour or more | `text`, `voice`, `art`, pictures and layers |
| `frame` | 1 colour or more | `picture`, `fx`, layers |
| `profile` | 2 colours | `background`, `fx`, layers |
| `theme` (chat) | 2 colours, for the bubbles | `background`, layers |
| `color` (name) | 1 colour or more | `glow` a colour, `"fx": "flow"` the colours walk |
| `font` (name) | `file` from `fonts/` | `size` 50–200, when the letters are too small or big |
| `badge` | `picture` or `emoji` | `move`, layers |
| `effect` | layers | Flies over the chat when a message is sent |
| `dot` | 1 colour or more | |
| `pack` (emoji) | `file` from `emoji/` | `picture` for the shop |
| `stickers` | `pictures`, up to 60 names | |
| `board` (chess) | 2 colours: light, dark | a third colour for the last move |
| `pieces` (chess) | `folder`: a folder in `pictures/` with 12 pictures, or 4 colours | With colours: white piece, its lines, black piece, its lines |
| `cards` (Yuno) | 2 colours | `picture`, layers |
| `dice` (Ludo) | 2 colours: dice, points | |
| `domino` | 2 colours: tile, points | a third colour for the back, `picture` and layers on the back |
| `cue` (pool) | 3 colours | `fx` |
| `cloth` (pool table) | 2 colours: cloth, wood | |
| `set` | `items`: a list of two ids or more | One lower price for all. Who has a part pays only for the rest |

**Chess pieces.** Put 12 pictures in a folder like `pictures/my-pieces/`: `wk wq wr wb wn wp` for white and `bk bq br bb bn bp` for black (king, queen, rook, bishop, knight, pawn), each `.webp`, `.png` or `.jpg`. Square pictures of about 192 points look best. Then write `"folder": "my-pieces"`. The sets that are here come from lichess; who made them is in `pictures/PIECES.txt`. Before you take another one, look at its licence in [lichess' list](https://github.com/lichess-org/lila/blob/master/COPYING.md): many sets there may not be used in a shop.

Who sees the looks for games: dominoes, dice and the cards in a hand always look like their owner's. The pool table and cue are those of the player whose turn it is. In chess both boards and the pieces are shown when the game begins, then you each play on your own.

## Examples to copy

Every example is a whole file. Change the `id`, the names and the pictures.

**Frame** `items/frames/candy.json` – a picture with a see-through hole
```json
{ "id": "frame.candy", "kind": "frame", "name": "Candy", "ar": "حلوى", "price": 800, "colors": ["#FF8AC4", "#8AD4FF"], "picture": "candy/frame.webp", "move": "float", "test": true }
```

**Profile** `items/profile-themes/beach.json` – a background and falling petals
```json
{ "id": "profile.beach", "kind": "profile", "name": "Beach", "ar": "شاطئ", "price": 1200, "colors": ["#0E4A6B", "#F2A65A"], "background": "beach/wide.webp", "strength": 80, "fx": "petals", "test": true }
```

**Chat theme** `items/chat-themes/forest.json` – the colours are those of your own bubbles
```json
{ "id": "theme.forest", "kind": "theme", "name": "Forest", "ar": "غابة", "price": 700, "colors": ["#2E8B57", "#14532D"], "pattern": "leaf", "test": true }
```

**Name colour** and **name font**
```json
{ "id": "color.volcano", "kind": "color", "name": "Volcano", "ar": "بركان", "price": 400, "colors": ["#FF3D00", "#FFC400"], "glow": "#FF6A00", "fx": "flow", "test": true }
```
```json
{ "id": "font.brush", "kind": "font", "name": "Brush", "ar": "فرشاة", "price": 500, "file": "brush.ttf", "size": 105, "test": true }
```

**Badge** – with a picture, or only with an emoji
```json
{ "id": "badge.cactus", "kind": "badge", "name": "Cactus", "ar": "صبار", "price": 300, "emoji": "🌵", "test": true }
```

**Stickers** `items/sticker-packs/panda.json`
```json
{ "id": "stickers.panda", "kind": "stickers", "name": "Panda", "ar": "باندا", "price": 600, "pictures": ["panda/hi.webp", "panda/sad.webp", "panda/love.webp"], "test": true }
```

**Effect** – flies over the chat once when you send a message
```json
{ "id": "effect.stars", "kind": "effect", "name": "Star rain", "ar": "مطر نجوم", "price": 900, "layers": [{ "type": "many", "shape": "star", "colors": ["#FFD54A", "#FFFFFF"], "count": 24, "size": 5, "move": "fall" }], "test": true }
```

**Games**
```json
{ "id": "dice.ruby", "kind": "dice", "name": "Ruby", "ar": "ياقوت", "price": 500, "colors": ["#B3123F", "#FFFFFF"], "test": true }
```
```json
{ "id": "board.sand", "kind": "board", "name": "Sand", "ar": "رمل", "price": 600, "colors": ["#F3E3C3", "#C49A6C", "#FFD54A"], "test": true }
```

**Set** – several things for one price. They have to be in the shop for everyone already, so without `test` and `who`
```json
{ "id": "set.candy", "kind": "set", "name": "Candy set", "ar": "طقم الحلوى", "price": 1500, "items": ["frame.candy", "color.volcano"], "test": true }
```

Ready-made `fx`
- frame: `spin` `comet` `pulse` `ghosts` `maple` `crescent`
- profile: `snow` `petals` `stars` `glow` `bubbles` `hearts` `ghosts` `bats` `souls` `autumn`
- cue: `rings` `stripes` `diamonds` `flames` `stars`

Ready-made `art` for bubbles: `cat` `bunny` `heart` `star` `snow` `leaf` `flower` `paw` `cloud` `bolt` `ghost` `bat` `skull` `moon`

## Pictures: the easy way

| Word | For | What it does |
| --- | --- | --- |
| `pattern` | bubble, theme, profile | One to eight small pictures, repeated. Or a shape, like `"heart"` |
| `corner` | bubble | A picture at the lower corner. Small bubbles do not show it |
| `top` | bubble | Ears, horns, a hat: a small picture that is **half on** the upper edge, only on the first bubble of a row |
| `character` | bubble | A whole figure. It stands on the edge or beside the bubble and never covers words. See the next part |
| `background` | bubble, profile, theme | Fills everything. It is cut, never stretched |
| `picture` | frame, badge, cards | The main picture |
| `border` | bubble, frame | Colours of a line around it, or `{ "colors": [...], "neon": true, "width": 1.5, "move": "spin" }` |
| `strength` | with `pattern`, `background` | 0–100. A pattern behind words is best at 10–25 |
| `size` | with `pattern`, `picture` | See below |
| `move`, `speed` | with `picture`, `pattern` | `spin` `float` `pulse` `swing` `twinkle` …, speed 1–10 |

Good picture sizes (see-through background, `.webp` is smallest)

| For | Size |
| --- | --- |
| Pattern, corner, top, badge, sticker | 256 × 256 |
| Frame | 400 × 400. The hole in the middle has to be see-through, and all art stays in the outer fifth |
| Profile and chat background | 720 × 1280 |

## Characters on bubbles

Ears belong to the bubble, so `top` lays them half over its edge. A chibi figure is taller and has a face, and its lower half would lie on the words. For figures write `character` instead. The app then makes room for it between the messages.

```json
"character": "panda/peek.webp"
```

Or with everything you can change:

```json
"character": { "picture": "panda/wave.webp", "at": "side", "size": 60 }
```

| Word | What it does |
| --- | --- |
| `picture` | The figure. Or `pictures`: two to eight that follow each other like a small film |
| `at` | `top` (in the middle of the upper edge), `topleft`, `topright`, or `side`: beside the bubble, where the line is empty |
| `size` | How tall it is, 20–90. Normal is 44. A line of text is about 20 |
| `sit` | How deep it stands on the edge, 0–8. Normal is 4, so hands or feet touch the bubble. Words begin at 8 |
| `x` | Moves it a little to the side, −100 to 100 |
| `move`, `speed` | `float` `swing` `pulse`, 1–10. It moves around its feet |
| `when` | Normal is `first`: only on the first bubble of a row |

Which one?

| Your picture | Write |
| --- | --- |
| Ears, horns, a crown, a bow | `"top"` |
| A head that looks over an edge, with hands | `"character"` |
| A figure that sits or stands | `"character"`, `"size"` 50–60 |
| A tall figure, or one that waves or points | `"character"` with `"at": "side"`, `"size"` 60–80 |
| A very small one below | `"corner"` |

Tips
- **Cut off the empty space around the figure.** The app puts the lower end of the *picture* on the edge. With empty space below, the figure floats.
- Hands or feet belong at the very bottom of the picture.
- `corner` and a character at the `side` stand in the same place. Use only one of them.
- Under photos, videos and stickers there is no character. On voice messages it stands too.

Characters need app 1.9.29 and server 1.9.29. An older server leaves the character out and shows the rest of the bubble. An older app shows it above the words, but keeps less room for it.

## Layers: the full way

A look can have up to 8 layers, drawn one over the other. Up to 3 of them can move.

```json
"layers": [
  { "type": "glow", "colors": ["#FF3DB8"], "at": "topright", "size": 120, "strength": 40 },
  { "type": "picture", "picture": "crown.webp", "at": "top", "size": 38, "front": true, "move": "float" },
  { "type": "many", "shape": "spark", "colors": ["#FFFFFF"], "count": 14, "move": "twinkle" }
]
```

| `type` | What it draws |
| --- | --- |
| `picture` | One picture. With `"pictures": [...]` they follow each other like a small film |
| `shape` | One ready-made shape |
| `pattern` | Pictures or a shape, repeated |
| `many` | Small things that fall, rise, twinkle or float. `count` 1–30 |
| `fill` | Colours. `turn` is the direction, `"move": "flow"` lets them walk |
| `border` | A line around the edge. `neon` makes it glow |
| `glow` | A soft light |
| `shine` | A light that runs over it |
| `grid` | The floor of an old video game |
| `sun` | A sun with stripes |

| Word | What it does |
| --- | --- |
| `at` | `center` `top` `bottom` `left` `right` `topleft` `topright` `bottomleft` `bottomright`. In bubbles also `start` and `end` |
| `x`, `y` | Moves it a little, −100 to 100 |
| `size` | 1–300. In bubbles in points (a line of text is about 20), everywhere else in percent |
| `turn`, `strength`, `width` | Degrees, 0–100, width of a line |
| `move`, `speed` | `spin` `float` `pulse` `swing` `twinkle` `fall` `rise` `flow`, 1–10 |
| `when` | `always` `dark` `light` (the theme of the phone), `first` (first bubble of a row), `big` (not when it is very small) |
| `front` | `true`: over the edge, not cut off |
| `neon` | `true` for shapes and borders |
| `shape` | `heart` `star` `spark` `snow` `leaf` `flower` `cloud` `bolt` `ghost` `bat` `skull` `moon` `paw` `diamond` `triangle` `ring` `dot` `maple` |

Movement stops while a chat is scrolled and on slow phones, so the app stays smooth.

## shop.json

- `sections`: the order of the sections. `id` is a kind, or your own word that things name with `in`. Kinds that are not in the list come after it.
- `featured`: ids that stand on top, up to 12
- `banner`: `title`, `titleAr`, `text`, `textAr`, `colors`, `layers`, `from`, `until`, and `open`: the id of a section or of a thing. `"show": false` hides it

## When something is wrong

Look in the app at **Yuki team → Shop**, or run `python3 shop/tools/preview.py --check`.

| What you see | Why, and what to do |
| --- | --- |
| The thing does not appear | Wait ten minutes or press **Check now**. `"test": true` shows it only to the team. Look at `from` and `until` |
| "was not found in shop/pictures" | The name is not the same. Big and small letters count: `Cat.webp` is not `cat.webp` |
| "this is not written right" | Usually a comma: one is missing between two lines, or one is too many after the last. `"` has to be straight, not “curly” |
| "the id is already used" | Two files have the same `id`. Change it in the new one |
| A word is not known | It is written wrong, or your server is older than this guide |
| The picture has a white or black box | It has no see-through background. Save it again as `.webp` or `.png` with transparency |
| The picture is too big | More than 400 KB. Make it smaller (see the sizes above) or save it as `.webp` |
| The picture covers the words | `top` with a whole figure: use `character`. Pattern: `strength` 10–25 |
| I changed a picture and see the old one | The server looks every ten minutes. Then open the app again |

## Good to know

- Everything here can be read by everyone. Never put names of people, keys or passwords in this folder.
- Use only pictures and fonts that you may use. Licences of the fonts: `fonts/LICENSES.txt`.
- A file with a mistake stays out of the shop. All other things are not touched.
- When GitHub cannot be reached, the last good shop stays.
- New things need app 1.9.28. Older apps show the colours of new bubbles, frames and themes without the pictures.
- A new **kind** of thing, movement or place still needs an app update.
