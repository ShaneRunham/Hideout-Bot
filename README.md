# 🤖 Hideout Bot

A small personal Discord bot for my PC and my friends (its server is **The Hideout**), written in Python with
[discord.py](https://github.com/Rapptz/discord.py) and Discord's Components v2 cards. It puts Claude, notes, reminders
and the PC's files, links and clipboard one message away from my phone.

It used to watch the whole homelab (live status, alerts, TV, radio, consoles); that was cut back in December 2026 to
the parts I use every day.

## Channels

The bot builds and keeps the server's layout itself (`common.py` `LAYOUT`): categories, channels, icons and who can see them.

| | |
|---|---|
| **#claude** | Type and Claude answers, with images and files (below) |
| **#files** | Drop a file to save it on the PC |
| **#links** | Paste a link to open it in the PC's browser |
| **#notes** | Type a note: it's also appended to a notes file on the PC |
| **#logs** | What the bot and Claude did |
| **#commands** | A pinned guide to all of it, rewritten on every start |

## Slash commands

| | |
|---|---|
| `/ask`, `/new` | Ask Claude from any channel; start a fresh conversation |
| `/remind` | `30m`, `2h`, `18:00`…: a reminder that pings me here; `/reminders` lists and cancels them |
| `/note` | Save a note |
| `/getfile`, `/clip`, `/type` | Fetch a file from the PC, the PC's clipboard, or type text on the PC |
| `/setup`, `/cleanup` | Rebuild anything missing; clear a channel |

Right-click a message › **Apps › Copy to PC clipboard** sends it to the PC.

## Friends

- **Joining:** newcomers only see a welcome channel with a "Let me in" button; I approve or deny the request from a card
- **Crew role:** friends get the gaming and lounge channels (text and voice), nothing else

## Claude

In #claude (or `/ask` anywhere) messages go to Claude Code on the PC, with the same safety checks as my own chats. A
conversation carries on until it's been quiet for 30 minutes; images and files attached are passed along.

## Files

`bot.py` starts it and runs reminders · `commands.py` slash commands · `views.py` buttons · `server.py` the layout
and roles · `cards.py` the card helpers · `claude_chat.py` Claude · `remind.py` reminder times · `keyboard.py` /type ·
`make_art.py` the avatar, banner and card headers · `tests/` runs on every push.

> A cleaned copy of my private repo, updated automatically: personal details are swapped for placeholders and
> artwork and fonts are left out.
