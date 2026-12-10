"""Buttons and cards: Claude's Stop button, and the #welcome card with its join requests."""
from __future__ import annotations

import discord

import claude_chat

from typing import TYPE_CHECKING
import cards
from common import CREW_ROLE, OwnerView, owner_check, report_error, save_state

if TYPE_CHECKING:
    from bot import HomelabBot


def join_request_card(member: discord.Member, owner_id: int, outcome: str | None = None) -> cards.Card:
    """The request in #logs when someone presses Let me in; outcome replaces the buttons once Shane decides."""
    body = cards.text("-# 🚪 JOIN REQUEST", f"## {member.display_name}",
                      f"{member.mention} · @{member.name} · account made <t:{int(member.created_at.timestamp())}:R>",
                      outcome or f"<@{owner_id}> Approve gives them the Crew role; Deny removes them from the server.")
    tail = None if outcome else cards.row(JoinDecision("ok", member.id), JoinDecision("no", member.id))
    return cards.Card(cards.card("accent" if outcome else "gold",
                                 discord.ui.Section(body, accessory=discord.ui.Thumbnail(member.display_avatar.url)),
                                 tail))


class JoinDecision(discord.ui.DynamicItem[discord.ui.Button], template=r"hb:join:(?P<act>ok|no):(?P<uid>\d+)"):
    """Approve / Deny on a join request. The custom_id carries the decision and the person, so the buttons keep
    working after restarts (setup_hook: add_dynamic_items). Only Shane can press them."""

    def __init__(self, act: str, uid: int):
        super().__init__(discord.ui.Button(
            label="Approve" if act == "ok" else "Deny", custom_id=f"hb:join:{act}:{uid}",
            style=discord.ButtonStyle.success if act == "ok" else discord.ButtonStyle.danger))
        self.act, self.uid = act, uid

    @classmethod
    async def from_custom_id(cls, interaction, item, match):
        return cls(match["act"], int(match["uid"]))

    async def interaction_check(self, interaction):
        return await owner_check(interaction.client, interaction)

    async def callback(self, interaction: discord.Interaction):
        bot, g = interaction.client, interaction.guild
        bot.state.setdefault("join_requests", {}).pop(str(self.uid), None)
        save_state(bot.state)
        member = g.get_member(self.uid)
        if not member:
            try:
                member = await g.fetch_member(self.uid)
            except discord.NotFound:
                return await interaction.response.edit_message(view=cards.Card(cards.card("accent", cards.text(
                    "-# 🚪 JOIN REQUEST", "They've already left the server."))))
        if self.act == "ok":
            await member.add_roles(discord.utils.get(g.roles, name=CREW_ROLE), reason="Approved by Shane")
            outcome = "✅ Approved: they're in the Crew."
            try:  # a heads-up, if they accept DMs
                await member.send("You're in! The gaming channels in The Hideout are open now.")
            except discord.HTTPException:
                pass
        else:
            await member.kick(reason="Join request denied by Shane")
            outcome = "⛔ Denied: removed from the server."
        await interaction.response.edit_message(view=join_request_card(member, bot.owner_id, outcome))


class WelcomeCard(discord.ui.LayoutView):
    """The card in #welcome, the only thing a newcomer sees. Let me in gives them the Crew role, which opens GAMING
    and LOUNGE (nothing else: the rest of the server stays Shane's). Anyone in the server may press it: only Shane
    makes invites. custom_id hb:join keeps it working after restarts (setup_hook registers this view)."""

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(cards.card(
            "accent",
            cards.picture("attachment://welcome.png"),
            cards.text("Shane's server for gaming together.",
                       "🎮 **PS5 games** and ⛏️ **Minecraft**: text and voice channels",
                       "-# Press the button to ask Shane to let you into the Crew and its gaming channels."),
            cards.row(cards.button("Let me in", self.join, "hb:join", cards.Style.success, emoji="🎮"))))

    async def join(self, interaction: discord.Interaction):
        crew = discord.utils.get(interaction.guild.roles, name=CREW_ROLE)
        member = interaction.user
        if not crew or not isinstance(member, discord.Member):
            return await interaction.response.send_message("Something's not set up yet: ask Shane.", ephemeral=True)
        if crew in member.roles:
            return await interaction.response.send_message("You're already in: GAMING and LOUNGE are in the "
                                                           "channel list.", ephemeral=True)
        # Shane approves every join (2026-11-16): a request card in #logs that pings him
        bot = interaction.client
        pending = bot.state.setdefault("join_requests", {})
        if str(member.id) in pending:
            return await interaction.response.send_message("Already asked: Shane will let you in shortly.",
                                                           ephemeral=True)
        await interaction.response.send_message("Request sent: Shane will let you in shortly. The gaming "
                                                "channels appear here once he does.", ephemeral=True)
        logs = bot.ch("logs")
        msg = await logs.send(view=join_request_card(member, bot.owner_id),
                              allowed_mentions=discord.AllowedMentions(users=[discord.Object(bot.owner_id)]))
        pending[str(member.id)] = msg.id
        save_state(bot.state)

    async def on_error(self, interaction, error, item):
        await report_error(interaction, error)


class StopClaude(OwnerView):
    """The Stop button on the note that follows what Claude is doing."""

    def __init__(self, bot: "HomelabBot", run: claude_chat.Run):
        super().__init__(timeout=claude_chat.TIMEOUT)
        self.bot, self.run = bot, run

    @discord.ui.button(label="Stop", style=discord.ButtonStyle.secondary)
    async def stop(self, interaction, _):
        self.run.stop()
        await interaction.response.edit_message(content="-# Stopping…", view=None)
