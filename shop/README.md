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

When you take a file away, the thing is no longer for sale, but people who bought it keep it.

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
| `top` | bubble | A picture on the upper edge, only on the first bubble of a row |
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

## Good to know

- Everything here can be read by everyone. Never put names of people, keys or passwords in this folder.
- Use only pictures and fonts that you may use. Licences of the fonts: `fonts/LICENSES.txt`.
- A file with a mistake stays out of the shop. All other things are not touched.
- When GitHub cannot be reached, the last good shop stays.
- New things need app 1.9.28. Older apps show the colours of new bubbles, frames and themes without the pictures.
- A new **kind** of thing, movement or place still needs an app update.
