"""DM Shane from the homelab bot: `python3 ping_shane.py "<text>"`.
Claude chats use it to reach his phone when something he's waiting for is ready (the app's own push didn't arrive, 23 Dec 2026).
REST only (no gateway login), so it never disturbs the running bot. Reads DISCORD_BOT_TOKEN from .env and never prints it."""
import json, sys, urllib.request
from pathlib import Path

SHANE = 000000000000000000

def token():
    for line in Path(__file__).with_name(".env").read_text().splitlines():
        if line.startswith("DISCORD_BOT_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"\'')
    sys.exit("DISCORD_BOT_TOKEN missing from .env")

def call(path, body, tok):
    req = urllib.request.Request("https://discord.com/api/v10" + path, data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bot " + tok, "Content-Type": "application/json", "User-Agent": "DiscordBot (homelab, 1.0)"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        sys.exit('usage: ping_shane.py "<text>"')
    tok = token()
    dm = call("/users/@me/channels", {"recipient_id": str(SHANE)}, tok)
    call(f"/channels/{dm['id']}/messages", {"content": sys.argv[1][:1900], "allowed_mentions": {"parse": []}}, tok)
    print("sent")
