# Discord pack

Pictures and text for the Card Kiln Discord server. `preview.jpg` shows all of it; `server_setup.md` has the channels, roles and messages to paste.

## Where each file goes

| Files | Upload at | Size | Boost level needed |
|---|---|---|---|
| `server/icon.png` | Server Settings, Server Profile, Icon | 512 x 512 | none |
| `server/bot_avatar.png` | a bot's or webhook's picture | 512 x 512 | none |
| `server/banner.jpg` | Server Settings, Server Profile, Banner | 1920 x 1080 (Discord makes it smaller) | 2 |
| `server/invite_background.jpg` | Server Settings, Invites, or Boost Perks | 1920 x 1080 | 1 |
| `server/discovery_cover.jpg` | Server Settings, Discovery | 1920 x 1080 | none, but the server has to qualify for Discovery |
| `channels/*.png` | post as the first message in the channel of that name | 1600 x 400 | none |
| `events/*.jpg` | the cover picture when making a server event | 1760 x 704 | none |
| `roles/*.png` | Server Settings, Roles, the role's Icon | 64 x 64 | 2 |
| `emoji/*.png` | Server Settings, Emoji (choose them all at once: the names come from the files) | 128 x 128 | none: 39 of the 50 places |
| `emoji/animated/*.gif` | the same page | 128 x 128 | none, but only members with Nitro can use animated ones |
| `stickers/*.png` | Server Settings, Stickers | 320 x 320 | 5 places without boosts, 15 at level 1 |

Without boosts, start with these five stickers: `gg`, `in_response`, `your_turn`, `attack`, `skull`.

Discord moves its settings around now and then, so a page may have another name.

## Making it again

`source/build.py` makes every picture and checks its size against Discord's limits. It needs Python with Pillow and the game's `frontend` folder:

    python source/build.py PATH_TO_FRONTEND

To change a title, a colour or which picture is used, edit the lists in it (`CHANNELS`, `EVENTS`, `ROLES`, `MANA`, `FACES`, `STICKERS`). `source/render_props.py` made the pictures of the dice, coin and other props in Blender.
