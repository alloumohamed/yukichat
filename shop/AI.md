# Making things for the Yuki shop: for AIs

You make things for the shop of a chat app. A thing is one `.json` file and maybe some pictures. You cannot see the app, but `tools/preview.py` draws what the app draws. **Never say that something looks good before you have looked at its preview.**

All words are explained in [README.md](README.md). Read it once before you begin.

## Steps

1. **Look at what is there.** Open one or two files of the same kind in `items/`, and the pictures they use.
2. **Look at the user's pictures**, if there are any: size, see-through background, empty space around the figure, where the feet or hands are.
3. **Get the pictures ready** (table below) and put them in `pictures/<name>/`. The name of a picture has at most one folder: `panda/wave.webp`.
4. **Write the file** in the folder of its kind, with `"test": true`.
5. **Draw it:**

   ```bash
   python3 shop/tools/preview.py shop/items/bubbles/panda.json -o /tmp/panda.png
   ```

6. **Open the picture and look at it.** Use the list below. Repair every mistake, and every hint unless the user wants it that way. Draw it again until it is right.
7. When it moves, draw it with `--gif` too, and look at some pictures of the film.
8. **Check the whole shop.** It has to end with `0 with mistakes`:

   ```bash
   python3 shop/tools/preview.py --check
   ```

9. Show the preview to the user. Take `"test": true` away only when they say so. Do not save previews in `shop/`.

## Look for this in the preview

- Can every word be read, on the dark and on the light phone? If not: `strength` of the pattern down to 10–25, or another `text` colour.
- Does a picture touch the words or the face in a frame?
- Does a character stand on the edge? When it floats, cut the empty space below it. When it sinks in, make `sit` smaller.
- Is something cut off at the side of the phone?
- Is the short bubble ("ok") fine too, not only the long one?
- Does a picture have a box around it? Then it has no see-through background.
- Does it still look good when it is small? Badges and frames are mostly seen very small.

## Pictures

| For | Size | Rules |
| --- | --- | --- |
| `character` | about 256 tall | See-through. Cut to the figure, no empty space. Feet or hands at the lower edge |
| `top` (ears, horns) | 256 wide | See-through, cut to the art. The lower half lies on the bubble |
| `corner`, `pattern`, badge, sticker | 256 × 256 | See-through |
| Frame | 400 × 400 | The hole in the middle is see-through. All art stays in the outer fifth, and it is thin |
| Background of a profile or theme | 720 × 1280 | Calm, with nothing important at the edges |
| Chess pieces | 192 × 192 | 12 files: `wk wq wr wb wn wp bk bq br bb bn bp` |

Cut a figure and save it small (Pillow):

```python
from PIL import Image
im = Image.open('in.png').convert('RGBA')
im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
im.thumbnail((256, 256))
im.save('shop/pictures/panda/wave.webp', quality=88)
```

## Where things go on a bubble

Numbers are points of the phone. A bubble with one line is 36 high, and words begin 8 below its upper edge.

| You have | Write | Size |
| --- | --- | --- |
| Ears, horns, a hat | `"top": "x/ears.webp"` | always 34 |
| A figure that looks over the edge, sits or stands | `"character": "x/peek.webp"` | 44 |
| A tall figure, or one that waves | `"character": { "picture": "x/wave.webp", "at": "side", "size": 60 }` | 20–90 |
| Something tiny below | `"corner": "x/mini.webp"` | always 34 |
| Small things in the back | `"pattern": ["x/a.webp", "x/b.webp"], "strength": 18, "size": 22` | 16–30 |

Never use `corner` together with a character at the `side`: they stand in the same place. Use one big idea for each bubble. A character, a pattern and a border are enough.

A whole file:

```json
{
  "id": "bubble.panda",
  "kind": "bubble",
  "name": "Panda",
  "ar": "باندا",
  "price": 900,
  "colors": ["#1F2933", "#0B1015"],
  "text": "#F5F7FA",
  "pattern": ["panda/leaf.webp"],
  "strength": 16,
  "size": 22,
  "border": { "colors": ["#7BE0A3", "#3FA7FF"], "neon": true, "width": 1.2 },
  "character": "panda/peek.webp",
  "test": true
}
```

## Rules

- **Never change the `id` of a file that is there already, and never delete or rename one unless the user asks for it.** Everyone who bought the thing would lose it.
- A new `id` is the kind, a point and a short name: `bubble.panda`. Small letters, numbers, `-` and `_`. It may be there only once.
- Give every thing a `name` and an Arabic name `ar`.
- Everyone can read this folder. No names of people, no keys, no passwords, also not in `note`. Things for chosen people use `"who": "list:…"`, and the names stay on the server.
- Use only pictures and fonts that the user made or may use. Ask when you are not sure.
- At most 8 layers, 3 of them moving. Pictures up to 400 KB, better below 60. Phones have to stay fast.
- Use only words from README.md. There are no others: an unknown word does nothing.
- Everything has to be valid JSON: straight `"`, no comments, no comma after the last line.

## What the preview cannot show

- Ready-made `fx`, pool cues and pool tables: you see only their colours.
- Words are in another font than on the phone, so lines can break a little differently.
- The app stops movement while someone scrolls.

Tell the user to look once more in the real app, while `"test": true` is still there.
