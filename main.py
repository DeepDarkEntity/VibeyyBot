# vibeyy moderation bot — made by @ajmirr
# just paste ur token below and run it, sab kaam ho jayega


import os
DEFAULT_PREFIX = "!"
# paste your bot token here, between the quotes
BOT_TOKEN = ""


import discord
from discord.ext import commands
from discord import app_commands
import json
import random
import time
import asyncio
from datetime import datetime, timedelta


# pink theme cuz ofc
PINK = 0xFFB6C1
HOT_PINK = 0xFF69B4
DEEP_PINK = 0xFF1493


SPARKLES = ["✿", "❀", "˚₊·", "✧", "❁", "⋆"]


# random nudges asking for a rating, hits every 2 commands so it's not annoying
RATING_LINES = [
    "Psst... Having fun so far? Drop a rating for the bot whenever you get a sec using /rate <star> 🎀",
    "Hii, if the bot's been useful to you, a lil rating would mean the world 🩷 you can rate me using /rate <star>",
    "Two commands down already! Mind leaving a rating for me? means a lot, /rate <star> 🎀",
    "Okay but if you're vibing rn... A rating would make my whole day. /rate <star> ✿",
    "Not to be that bot but... Ratings help a ton, if you've got a sec 🩷",
    "Hey cutie, enjoying the commands? A quick rating would be appreciated. /rate <star> 🎀",
    "Just checking in - If you like what you see, a rating goes a long way. /rate <star> ✧",
    "Small favor? Ff the bot's working well for you, Rate it whenever 🩷 /rate <star>",
]


# no db setup needed, everything just lives in json files, keeping it simple
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)




def _path(name):
    return os.path.join(DATA_DIR, name)




def load(name, default):
    p = _path(name)
    if not os.path.exists(p):
        with open(p, "w") as f:
            json.dump(default, f)
        return default
    with open(p, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return default




def save(name, data):
    with open(_path(name), "w") as f:
        json.dump(data, f, indent=2)




prefixes = load("prefixes.json", {})
warns = load("warns.json", {})
tags = load("tags.json", {})
autoroles = load("autoroles.json", {})
dm_welcomes = load("dmwelcomes.json", {})
dm_leaves = load("dmleaves.json", {})
reaction_roles = load("reactionroles.json", {})
giveaways = load("giveaways.json", {})
ratings = load("ratings.json", {})  # { guild_id: { user_id: {"stars": x, "review": "...", "at": "..."} } }
rating_prompt_times = load("ratingprompts.json", {})  # uid -> last time we nagged them, unix timestamp


usage_counts = {}  # resets on restart, just for the nag message timing




def has_rated(uid):
    # checks if this user has rated the bot in any server, so we stop nagging them for good
    for server_ratings in ratings.values():
        if uid in server_ratings:
            return True
    return False




def get_prefix(bot, message):
    if message.guild is None:
        return DEFAULT_PREFIX
    gid = str(message.guild.id)
    return prefixes.get(gid, DEFAULT_PREFIX)




intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.guilds = True


bot = commands.Bot(command_prefix=get_prefix, intents=intents, help_command=None)
bot.launch_time = time.time()




def pink_embed(title=None, description=None, color=PINK):
    e = discord.Embed(title=title, description=description, color=color)
    e.set_footer(text=f"{random.choice(SPARKLES)} VIBEYY MODERATION")
    return e




def is_mod():
    async def predicate(ctx):
        return ctx.author.guild_permissions.manage_guild or ctx.author.guild_permissions.administrator
    return commands.check(predicate)




async def bump_usage(ctx_or_interaction, user, channel):
    uid = str(user.id)


    if has_rated(uid):
        return  # they already rated us, no need to keep asking


    usage_counts[uid] = usage_counts.get(uid, 0) + 1
    if usage_counts[uid] % 2 != 0:
        return  # only nag every 2nd command


    last_nag = rating_prompt_times.get(uid)
    now = time.time()
    if last_nag is not None and now - last_nag < 86400:
        return  # already nagged within the last 24 hours, chill


    rating_prompt_times[uid] = now
    save("ratingprompts.json", rating_prompt_times)
    try:
        e = pink_embed(description=random.choice(RATING_LINES))
        await channel.send(embed=e)
    except Exception:
        pass




@bot.event
async def on_command_completion(ctx):
    if ctx.guild is not None:
        await bump_usage(ctx, ctx.author, ctx.channel)




@bot.event
async def on_ready():
    print(f"logged in as {bot.user} - VIBEYY MODERATION is up")
    try:
        synced = await bot.tree.sync()
        print(f"synced {len(synced)} slash commands")
    except Exception as e:
        print(f"slash sync failed: {e}")
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching, name=" Pookieee <3 🎀"))
            
   
@bot.event
async def on_ready():
    # Set status to Do Not Disturb (dnd)
    await bot.change_presence(status=discord.Status.idle)




# help + prefix stuff


@bot.hybrid_command(name="help", description="Shows every command the bot has")
async def help_cmd(ctx):
    e = pink_embed(title="✿ Vibeyy Moderation - Command List")
    e.description = " Use the prefix shown below, or slash commands anywhere."
    e.add_field(name="🎀 Moderation", value=(
        "`kick` - Kick a member.\n"
        "`ban` - Ban a member.\n"
        "`unban` - Unban a user by their ID.\n"
        "`softban` - Kick a member and clear their recent messages.\n"
        "`mute` - Timeout a member.\n"
        "`unmute` - Remove a member's timeout.\n"
        "`warn` - Warn a member.\n"
        "`warnings` - View a member's warnings.\n"
        "`clearwarnings` - Clear a member's warnings.\n"
        "`purge` - Delete a bunch of messages.\n"
        "`lock` / `unlock` - Lock or unlock the current channel.\n"
        "`lockall` / `unlockall` - Lock or unlock every channel.\n"
        "`slowmode` - Set the channel's slowmode.\n"
        "`nickname` - Change a member's nickname.\n"
        "`addrole` / `removerole` - Give or remove a role."
    ), inline=False)
    e.add_field(name="🩷 Info", value=(
        "`ping` - Check the bot's latency.\n"
        "`uptime` - See how long the bot's been running.\n"
        "`botinfo` - Basic info about the bot.\n"
        "`serverinfo` - Info about this server.\n"
        "`userinfo` - Info about a member.\n"
        "`avatar` / `banner` - See a member's avatar or banner.\n"
        "`roleinfo` - Info about a role.\n"
        "`channelinfo` - Info about a channel.\n"
        "`invite` - Get an invite link for the bot."
    ), inline=False)
    e.add_field(name="✧ Server Setup", value=(
        "`autorole` - Set a role given automatically on join.\n"
        "`dmwelcome` / `dmwelcomeremove` - Set or remove a DM greeting.\n"
        "`dmleave` / `dmleaveremove` - Set or remove a DM leave message.\n"
        "`reactionrole` / `unreactionrole` - Set up or remove a reaction role.\n"
        "`prefix` - Change the server's command prefix."
    ), inline=False)
    e.add_field(name="❀ Fun & Utility", value=(
        "`announce` - Send an announcement as the bot.\n"
        "`embed` - Make a custom embed.\n"
        "`poll` - Start a yes/no poll.\n"
        "`giveaway` / `gend` - Start or end a giveaway.\n"
        "`tag` / `taglist` / `deletetag` - Create, view, or delete tags.\n"
        "`8ball` - Ask the magic 8ball a question.\n"
        "`coinflip` - Flip a coin.\n"
        "`rate` / `ratings` - Rate the bot or view ratings."
    ), inline=False)
    e.add_field(name="🌸 About", value="`about` - Learn about the bot and its creator.", inline=False)
    await ctx.send(embed=e)
    # Check if the command was triggered as a slash command
    if ctx.interaction:
        # Sends the ephemeral "Only you can see this" message
        await ctx.send(embed=e, ephemeral=True)
    else:
        # Sends a normal, public message for the prefix !help
        await ctx.send(embed=e)




@bot.hybrid_command(name="prefix", description="changes the server's command prefix")
@app_commands.describe(new_prefix="the new prefix you want to use")
@commands.has_permissions(manage_guild=True)
async def prefix_cmd(ctx, new_prefix: str):
    if len(new_prefix) > 5:
        return await ctx.send(embed=pink_embed(description="keep it short please, 5 characters max 🎀"))
    prefixes[str(ctx.guild.id)] = new_prefix
    save("prefixes.json", prefixes)
    await ctx.send(embed=pink_embed(description=f"prefix updated to `{new_prefix}` ✿"))




# info commands


@bot.hybrid_command(name="ping", description="check the bot's latency")
async def ping_cmd(ctx):
    await ctx.send(embed=pink_embed(description=f"pong! `{round(bot.latency * 1000)}ms` 🎀"))




@bot.hybrid_command(name="uptime", description="how long the bot has been running")
async def uptime_cmd(ctx):
    seconds = int(time.time() - bot.launch_time)
    d, r = divmod(seconds, 86400)
    h, r = divmod(r, 3600)
    m, s = divmod(r, 60)
    await ctx.send(embed=pink_embed(description=f"up for `{d}d {h}h {m}m {s}s` ✧"))




@bot.hybrid_command(name="botinfo", description="Basic info about the bot")
async def botinfo_cmd(ctx):
    e = pink_embed(title="✿ VIBEYY MODERATION")
    e.add_field(name="servers", value=str(len(bot.guilds)))
    e.add_field(name="users", value=str(len(bot.users)))
    e.add_field(name="latency", value=f"{round(bot.latency*1000)}ms")
    e.description = "**Custom Bot Made By @ajmirr For Vibeyy**"
    await ctx.send(embed=e)




@bot.hybrid_command(name="serverinfo", description="Info about this server")
async def serverinfo_cmd(ctx):
    g = ctx.guild
    e = pink_embed(title=f"✿ {g.name}")
    if g.icon:
        e.set_thumbnail(url=g.icon.url)
    e.add_field(name="owner", value=str(g.owner))
    e.add_field(name="members", value=str(g.member_count))
    e.add_field(name="roles", value=str(len(g.roles)))
    e.add_field(name="channels", value=str(len(g.channels)))
    e.add_field(name="created", value=g.created_at.strftime("%b %d, %Y"))
    e.add_field(name="boosts", value=str(g.premium_subscription_count))
    await ctx.send(embed=e)




@bot.hybrid_command(name="userinfo", description="Info about a member")
@app_commands.describe(member="who you wanna check")
async def userinfo_cmd(ctx, member: discord.Member = None):
    member = member or ctx.author
    e = pink_embed(title=f"✿ {member}")
    e.set_thumbnail(url=member.display_avatar.url)
    e.add_field(name="joined server", value=member.joined_at.strftime("%b %d, %Y"))
    e.add_field(name="account created", value=member.created_at.strftime("%b %d, %Y"))
    roles = [r.mention for r in member.roles if r.name != "@everyone"]
    e.add_field(name="roles", value=", ".join(roles) if roles else "none", inline=False)
    await ctx.send(embed=e)




@bot.hybrid_command(name="avatar", description="Grab someone's avatar")
@app_commands.describe(member="who you wanna check")
async def avatar_cmd(ctx, member: discord.Member = None):
    member = member or ctx.author
    e = pink_embed(title=f"{member.name}'s avatar")
    e.set_image(url=member.display_avatar.url)
    await ctx.send(embed=e)




@bot.hybrid_command(name="banner", description="Grab someone's banner")
@app_commands.describe(member="who you wanna check")
async def banner_cmd(ctx, member: discord.Member = None):
    member = member or ctx.author
    user = await bot.fetch_user(member.id)
    if not user.banner:
        return await ctx.send(embed=pink_embed(description="they don't have a banner set 🎀"))
    e = pink_embed(title=f"{member.name}'s banner")
    e.set_image(url=user.banner.url)
    await ctx.send(embed=e)




@bot.hybrid_command(name="roleinfo", description="Info about a role")
@app_commands.describe(role="the role you wanna check")
async def roleinfo_cmd(ctx, role: discord.Role):
    e = pink_embed(title=f"✿ {role.name}", color=role.color.value or PINK)
    e.add_field(name="members", value=str(len(role.members)))
    e.add_field(name="position", value=str(role.position))
    e.add_field(name="mentionable", value=str(role.mentionable))
    await ctx.send(embed=e)




@bot.hybrid_command(name="channelinfo", description="Info about a channel")
@app_commands.describe(channel="the channel you wanna check")
async def channelinfo_cmd(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    e = pink_embed(title=f"✿ #{channel.name}")
    e.add_field(name="id", value=str(channel.id))
    e.add_field(name="category", value=channel.category.name if channel.category else "none")
    e.add_field(name="created", value=channel.created_at.strftime("%b %d, %Y"))
    await ctx.send(embed=e)




# moderation stuff, the actual point of the bot lol


@bot.hybrid_command(name="kick", description="Kick a member")
@app_commands.describe(member="Who to kick", reason="Reason")
@commands.has_permissions(kick_members=True)
async def kick_cmd(ctx, member: discord.Member, *, reason: str = "No reason"):
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        return await ctx.send(embed=pink_embed(description="You can't kick someone with an equal or higher role 🎀"))
    await member.kick(reason=reason)
    await ctx.send(embed=pink_embed(description=f"**Kicked {member} ✿ reason: {reason}**"))




@bot.hybrid_command(name="ban", description="Ban a member")
@app_commands.describe(member="Who to ban", reason="Why you're banning them")
@commands.has_permissions(ban_members=True)
async def ban_cmd(ctx, member: discord.Member, *, reason: str = "No reason given"):
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        return await ctx.send(embed=pink_embed(description="You can't ban someone with an equal or higher role 🎀"))
    await member.ban(reason=reason)
    await ctx.send(embed=pink_embed(description=f"**Banned {member} ✿ reason: {reason}**"))




@bot.hybrid_command(name="unban", description="Unban someone by their user ID")
@app_commands.describe(user_id="The id of the user to unban")
@commands.has_permissions(ban_members=True)
async def unban_cmd(ctx, user_id: str):
    try:
        user = await bot.fetch_user(int(user_id))
        await ctx.guild.unban(user)
        await ctx.send(embed=pink_embed(description=f"**Unbanned {user} ✿**"))
    except Exception:
        await ctx.send(embed=pink_embed(description="Couldn't find that user id in the ban list 🎀"))




@bot.hybrid_command(name="softban", description="Kick a member and delete their recent messages")
@app_commands.describe(member="Who to softban", reason="Why you're softbanning them")
@commands.has_permissions(ban_members=True)
async def softban_cmd(ctx, member: discord.Member, *, reason: str = "No reason given"):
    await member.ban(reason=reason, delete_message_days=1)
    await ctx.guild.unban(member)
    await ctx.send(embed=pink_embed(description=f"**Softbanned {member} ✿ their recent messages got cleared**"))




@bot.hybrid_command(name="mute", description="Timeout a member")
@app_commands.describe(member="who to mute", minutes="How long in minutes", reason="Why you're muting them")
@commands.has_permissions(moderate_members=True)
async def mute_cmd(ctx, member: discord.Member, minutes: int = 10, *, reason: str = "No reason given"):
    duration = timedelta(minutes=minutes)
    await member.timeout(duration, reason=reason)
    await ctx.send(embed=pink_embed(description=f"**Muted {member} for `{minutes}m` ✿ reason: {reason}**"))




@bot.hybrid_command(name="unmute", description="Remove a member's timeout")
@app_commands.describe(member="who to unmute")
@commands.has_permissions(moderate_members=True)
async def unmute_cmd(ctx, member: discord.Member):
    await member.timeout(None)
    await ctx.send(embed=pink_embed(description=f"**Unmuted {member} ✿**"))




@bot.hybrid_command(name="warn", description="Warn a member")
@app_commands.describe(member="Who to warn", reason="Why you're warning them")
@commands.has_permissions(moderate_members=True)
async def warn_cmd(ctx, member: discord.Member, *, reason: str = "No reason given"):
    gid, uid = str(ctx.guild.id), str(member.id)
    warns.setdefault(gid, {}).setdefault(uid, [])
    warns[gid][uid].append({"reason": reason, "by": str(ctx.author), "at": datetime.utcnow().isoformat()})
    save("warns.json", warns)
    await ctx.send(embed=pink_embed(description=f"**Warned {member} ✿ reason: {reason}\nThey now have `{len(warns[gid][uid])}` warning(s)**"))




@bot.hybrid_command(name="warnings", description="See a member's warnings")
@app_commands.describe(member="Who to check")
async def warnings_cmd(ctx, member: discord.Member = None):
    member = member or ctx.author
    gid, uid = str(ctx.guild.id), str(member.id)
    user_warns = warns.get(gid, {}).get(uid, [])
    if not user_warns:
        return await ctx.send(embed=pink_embed(description=f"**{member} has no warnings ✿**"))
    e = pink_embed(title=f"**Warnings for {member}**")
    for i, w in enumerate(user_warns, 1):
        e.add_field(name=f"#{i}", value=f"{w['reason']} — by {w['by']}", inline=False)
    await ctx.send(embed=e)




@bot.hybrid_command(name="clearwarnings", description="Clear all warnings for a member")
@app_commands.describe(member="who to clear")
@commands.has_permissions(manage_guild=True)
async def clearwarnings_cmd(ctx, member: discord.Member):
    gid, uid = str(ctx.guild.id), str(member.id)
    warns.setdefault(gid, {})[uid] = []
    save("warns.json", warns)
    await ctx.send(embed=pink_embed(description=f"**Cleared all warnings for {member} ✿**"))




@bot.hybrid_command(name="purge", description="Delete a bunch of messages at once")
@app_commands.describe(amount="How many messages to delete")
@commands.has_permissions(manage_messages=True)
async def purge_cmd(ctx, amount: int):
    amount = max(1, min(amount, 100))
    deleted = await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(embed=pink_embed(description=f"**Cleared `{len(deleted)-1}` messages ✿**"))
    await asyncio.sleep(3)
    try:
        await msg.delete()
    except Exception:
        pass




@bot.hybrid_command(name="lock", description="Lock the current channel")
@commands.has_permissions(manage_channels=True)
async def lock_cmd(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
    await ctx.send(embed=pink_embed(description="**Channel locked 🎀**"))




@bot.hybrid_command(name="unlock", description="Unlock the current channel")
@commands.has_permissions(manage_channels=True)
async def unlock_cmd(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
    await ctx.send(embed=pink_embed(description="**Channel unlocked ✿**"))




@bot.hybrid_command(name="lockdown", description="Lock every text channel on the server")
@commands.has_permissions(administrator=True)
async def lockall_cmd(ctx):
    for ch in ctx.guild.text_channels:
        try:
            await ch.set_permissions(ctx.guild.default_role, send_messages=False)
        except Exception:
            pass
    await ctx.send(embed=pink_embed(description="**Locked every channel on the server 🎀**"))




@bot.hybrid_command(name="unlocklockdown", description="**Unlock every text channel on the server**")
@commands.has_permissions(administrator=True)
async def unlockall_cmd(ctx):
    for ch in ctx.guild.text_channels:
        try:
            await ch.set_permissions(ctx.guild.default_role, send_messages=True)
        except Exception:
            pass
    await ctx.send(embed=pink_embed(description="**Unlocked every channel on the server ✿**"))




@bot.hybrid_command(name="slowmode", description="Set slowmode for the current channel")
@app_commands.describe(seconds="delay in seconds, 0 to turn off")
@commands.has_permissions(manage_channels=True)
async def slowmode_cmd(ctx, seconds: int):
    await ctx.channel.edit(slowmode_delay=max(0, seconds))
    if seconds == 0:
        await ctx.send(embed=pink_embed(description="**Slowmode turned off ✿**"))
    else:
        await ctx.send(embed=pink_embed(description=f"**Slowmode set to `{seconds}s` 🎀**"))




@bot.hybrid_command(name="nickname", description="Change a member's nickname")
@app_commands.describe(member="Who to rename", new_nick="The new nickname")
@commands.has_permissions(manage_nicknames=True)
async def nickname_cmd(ctx, member: discord.Member, *, new_nick: str = None):
    await member.edit(nick=new_nick)
    await ctx.send(embed=pink_embed(description=f"**Changed {member}'s nickname ✿**"))




@bot.hybrid_command(name="addrole", description="Give a role to a member")
@app_commands.describe(member="who gets the role", role="which role")
@commands.has_permissions(manage_roles=True)
async def addrole_cmd(ctx, member: discord.Member, role: discord.Role):
    await member.add_roles(role)
    await ctx.send(embed=pink_embed(description=f"**Gave __{role.name}__ to {member} ✿**"))




@bot.hybrid_command(name="removerole", description="Remove a role from a member")
@app_commands.describe(member="who loses the role", role="which role")
@commands.has_permissions(manage_roles=True)
async def removerole_cmd(ctx, member: discord.Member, role: discord.Role):
    await member.remove_roles(role)
    await ctx.send(embed=pink_embed(description=f"**Removed __{role.name__} from {member} ✿**"))




# server setup stuff — autorole, welcome/leave, reaction roles


@bot.hybrid_command(name="autorole", description="Set a role members get automatically on join")
@app_commands.describe(role="the role to auto-assign")
@commands.has_permissions(manage_roles=True)
async def autorole_cmd(ctx, role: discord.Role):
    autoroles[str(ctx.guild.id)] = role.id
    save("autoroles.json", autoroles)
    await ctx.send(embed=pink_embed(description=f"**New members will now automatically get __{role.name}__ ✿**"))




@bot.hybrid_command(name="dmwelcome", description="Set a custom dm greeting sent to members when they join")
@app_commands.describe(message="use {user} and {server} as placeholders")
@commands.has_permissions(manage_guild=True)
async def dmwelcome_cmd(ctx, *, message: str = "**Heyy {user}, Welcome to {server}! 🎀**"):
    dm_welcomes[str(ctx.guild.id)] = message
    save("dmwelcomes.json", dm_welcomes)
    await ctx.send(embed=pink_embed(description="New members will now get a dm greeting from me ✿"))




@bot.hybrid_command(name="dmwelcomeremove", description="Turn off the dm greeting")
@commands.has_permissions(manage_guild=True)
async def dmwelcomeremove_cmd(ctx):
    dm_welcomes.pop(str(ctx.guild.id), None)
    save("dmwelcomes.json", dm_welcomes)
    await ctx.send(embed=pink_embed(description="**Dm greeting turned off 🎀**"))




@bot.hybrid_command(name="dmleave", description="Set a custom dm sent to members when they leave")
@app_commands.describe(message="use {user} and {server} as placeholders")
@commands.has_permissions(manage_guild=True)
async def dmleave_cmd(ctx, *, message: str = "**Sad to see you leave {server} 🥀**"):
    dm_leaves[str(ctx.guild.id)] = message
    save("dmleaves.json", dm_leaves)
    await ctx.send(embed=pink_embed(description="Members will now get a dm when they leave ✿"))




@bot.hybrid_command(name="dmleaveremove", description="Turn off the dm leave message")
@commands.has_permissions(manage_guild=True)
async def dmleaveremove_cmd(ctx):
    dm_leaves.pop(str(ctx.guild.id), None)
    save("dmleaves.json", dm_leaves)
    await ctx.send(embed=pink_embed(description="**Dm leave message turned off 🎀**"))




@bot.hybrid_command(name="reactionrole", description="Set up a reaction role on a message")
@app_commands.describe(message_id="the message id to watch", emoji="The emoji to react with", role="The role that will be given when someone reacts with this emoji")
@commands.has_permissions(manage_roles=True)
async def reactionrole_cmd(ctx, message_id: str, emoji: str, role: discord.Role):
    gid = str(ctx.guild.id)
    reaction_roles.setdefault(gid, {})
    reaction_roles[gid][message_id] = reaction_roles[gid].get(message_id, {})
    reaction_roles[gid][message_id][emoji] = role.id
    save("reactionroles.json", reaction_roles)
    try:
        msg = await ctx.channel.fetch_message(int(message_id))
        await msg.add_reaction(emoji)
    except Exception:
        pass
    await ctx.send(embed=pink_embed(description=f"**Reacting with {emoji} on that message now gives {role.name} ✿**"))




@bot.hybrid_command(name="unreactionrole", description="Remove a reaction role setup from a message")
@app_commands.describe(message_id="the message id", emoji="The emoji tied to it")
@commands.has_permissions(manage_roles=True)
async def unreactionrole_cmd(ctx, message_id: str, emoji: str):
    gid = str(ctx.guild.id)
    if gid in reaction_roles and message_id in reaction_roles[gid]:
        reaction_roles[gid][message_id].pop(emoji, None)
        save("reactionroles.json", reaction_roles)
    await ctx.send(embed=pink_embed(description="**Reaction role removed 🎀**"))




@bot.event
async def on_member_join(member):
    gid = str(member.guild.id)
    if gid in autoroles:
        role = member.guild.get_role(autoroles[gid])
        if role:
            try:
                await member.add_roles(role)
            except Exception:
                pass
    if gid in dm_welcomes:
        text = dm_welcomes[gid].replace("{user}", member.name).replace("{server}", member.guild.name)
        try:
            await member.send(embed=pink_embed(description=text))
        except Exception:
            pass  # DMs Closed




@bot.event
async def on_member_remove(member):
    gid = str(member.guild.id)
    if gid in dm_leaves:
        text = dm_leaves[gid].replace("{user}", member.name).replace("{server}", member.guild.name)
        try:
            await member.send(embed=pink_embed(description=text))
        except Exception:
            pass  # DMs Closed or they blocked the bot




@bot.event
async def on_raw_reaction_add(payload):
    if payload.member is None or payload.member.bot:
        return
    gid = str(payload.guild_id)
    mid = str(payload.message_id)
    emoji = str(payload.emoji)
    if gid in reaction_roles and mid in reaction_roles[gid] and emoji in reaction_roles[gid][mid]:
        guild = bot.get_guild(payload.guild_id)
        role = guild.get_role(reaction_roles[gid][mid][emoji])
        if role:
            try:
                await payload.member.add_roles(role)
            except Exception:
                pass




@bot.event
async def on_raw_reaction_remove(payload):
    gid = str(payload.guild_id)
    mid = str(payload.message_id)
    emoji = str(payload.emoji)
    if gid in reaction_roles and mid in reaction_roles[gid] and emoji in reaction_roles[gid][mid]:
        guild = bot.get_guild(payload.guild_id)
        member = guild.get_member(payload.user_id)
        role = guild.get_role(reaction_roles[gid][mid][emoji])
        if member and role:
            try:
                await member.remove_roles(role)
            except Exception:
                pass




# fun + utility stuff, tags, giveaways, ratings, all that


@bot.hybrid_command(name="announce", description="Send an announcement as the bot")
@app_commands.describe(message="what you want the bot to say")
@commands.has_permissions(manage_guild=True)
async def announce_cmd(ctx, *, message: str):
    await ctx.send(message)




@bot.hybrid_command(name="embed", description="Make a custom pink embed")
@app_commands.describe(title="the embed title", description="The embed body text")
@commands.has_permissions(manage_guild=True)
async def embed_cmd(ctx, title: str, *, description: str):
    await ctx.send(embed=pink_embed(title=title, description=description))




@bot.hybrid_command(name="poll", description="Start a quick yes/no poll")
@app_commands.describe(question="the poll question")
async def poll_cmd(ctx, *, question: str):
    e = pink_embed(title="🗳️ poll", description=question)
    msg = await ctx.send(embed=e)
    await msg.add_reaction("✅")
    await msg.add_reaction("❌")




@bot.hybrid_command(name="giveaway", description="Start a giveaway")
@app_commands.describe(minutes="How long the giveaway runs for", prize="What's being given away")
@commands.has_permissions(manage_guild=True)
async def giveaway_cmd(ctx, minutes: int, *, prize: str):
    e = pink_embed(title="🎉 Giveaway time!", description=f"**Prize:** {prize}\n**React with 🎉 to enter**\n**Ends in `{minutes}` minute(s)**")
    msg = await ctx.send(embed=e)
    await msg.add_reaction("🎉")
    giveaways[str(msg.id)] = {"channel": ctx.channel.id, "prize": prize, "ends": time.time() + minutes * 60}
    save("giveaways.json", giveaways)


    async def end_later():
        await asyncio.sleep(minutes * 60)
        await finish_giveaway(str(msg.id))


    bot.loop.create_task(end_later())




async def finish_giveaway(msg_id):
    data = giveaways.get(msg_id)
    if not data:
        return
    channel = bot.get_channel(data["channel"])
    try:
        msg = await channel.fetch_message(int(msg_id))
    except Exception:
        return
    users = []
    for reaction in msg.reactions:
        if str(reaction.emoji) == "🎉":
            users = [u async for u in reaction.users() if not u.bot]
    if users:
        winner = random.choice(users)
        await channel.send(embed=pink_embed(description=f"🎉 **{winner.mention}** Won the giveaway for **{data['prize']}**!\n**🎉 Congrats! ✿**"))
    else:
        await channel.send(embed=pink_embed(description="**No one entered the giveaway, So sadly there's no winner :( 🥀**"))
    giveaways.pop(msg_id, None)
    save("giveaways.json", giveaways)




@bot.hybrid_command(name="gend", description="End a giveaway early")
@app_commands.describe(message_id="the id of the giveaway message")
@commands.has_permissions(manage_guild=True)
async def gend_cmd(ctx, message_id: str):
    await finish_giveaway(message_id)
    await ctx.send(embed=pink_embed(description="Giveaway Ended ✿"))




@bot.hybrid_command(name="tag", description="Create or view a tag")
@app_commands.describe(name="the tag name", content="only needed when creating a new tag")
async def tag_cmd(ctx, name: str, *, content: str = None):
    gid = str(ctx.guild.id)
    tags.setdefault(gid, {})
    name = name.lower()
    if content:
        tags[gid][name] = content
        save("tags.json", tags)
        await ctx.send(embed=pink_embed(description=f"**Saved tag `{name}` ✿**"))
    else:
        if name in tags[gid]:
            await ctx.send(tags[gid][name])
        else:
            await ctx.send(embed=pink_embed(description="That tag doesn't exist 🎀"))




@bot.hybrid_command(name="taglist", description="See all tags on this server")
async def taglist_cmd(ctx):
    gid = str(ctx.guild.id)
    names = list(tags.get(gid, {}).keys())
    if not names:
        return await ctx.send(embed=pink_embed(description="**No tags saved yet 🎀**"))
    await ctx.send(embed=pink_embed(title="✿ tags", description=", ".join(f"`{n}`" for n in names)))




@bot.hybrid_command(name="deletetag", description="Delete a tag")
@app_commands.describe(name="the tag to delete")
async def deletetag_cmd(ctx, name: str):
    gid = str(ctx.guild.id)
    name = name.lower()
    if gid in tags and name in tags[gid]:
        tags[gid].pop(name)
        save("tags.json", tags)
        await ctx.send(embed=pink_embed(description=f"**Deleted tag `{name}` ✿**"))
    else:
        await ctx.send(embed=pink_embed(description="**That tag doesn't exist 🎀**"))




@bot.hybrid_command(name="8ball", description="ask the magic 8ball a question")
@app_commands.describe(question="what you wanna ask")
async def eightball_cmd(ctx, *, question: str):
    answers = ["**Yes, definitely 🎀**", "**Not looking good 🥀**", "**Ask again later ✧**",
               "**Absolutely!**", "**I wouldn't count on it**", "**It's certain ✿**",
               "**Very doubtful**", "**Signs point to yes 🩷**"]
    await ctx.send(embed=pink_embed(description=f"**{question}**\n{random.choice(answers)}"))




@bot.hybrid_command(name="coinflip", description="Flip a coin")
async def coinflip_cmd(ctx):
    result = random.choice(["heads", "tails"])
    await ctx.send(embed=pink_embed(description=f"**It landed on __{result}__! 🪙**"))




@bot.hybrid_command(name="about", description="Learn about the bot and its creator")
async def about_cmd(ctx):
    e = pink_embed(title="✿ About Vibeyy Moderation")
    e.description = "Every bot has a story, so here's mine."
    e.add_field(
        name="👩‍💻 The Developer",
        value=(
            "This bot was made by **Ajmir** (@ajmirr), a bot developer who made this bot for Vibeyy "
            
        ),
        inline=False,
    )
    e.add_field(
        name="🎀 The Reason",
        value=(
            "Vibeyy Moderation is a bot for yall. "
            "Every command here exists to keep her server safe, cute, and easy to run."
        ),
        inline=False,
    )
    await ctx.send(embed=e)




# ratings — The actual thing that got added. People rate 1-5, it saves,
# and /ratings shows the average + how many people rated + last few reviews
@bot.hybrid_command(name="rate", description="Leave a rating for the bot")
@app_commands.describe(stars="Rate from 1 to 5", review="Optional, Say why you rated it that")
async def rate_cmd(ctx, stars: int, *, review: str = None):
    stars = max(1, min(stars, 5))
    gid, uid = str(ctx.guild.id), str(ctx.author.id)
    ratings.setdefault(gid, {})
    ratings[gid][uid] = {
        "stars": stars,
        "review": review,
        "by": str(ctx.author),
        "at": datetime.utcnow().isoformat(),
    }
    save("ratings.json", ratings)
    await ctx.send(embed=pink_embed(description=f"**Thank you so much for the {'⭐' * stars} rating, It means a lot 🎀**"))




@bot.hybrid_command(name="ratings", description="See the bot's average rating for this server")
async def ratings_cmd(ctx):
    gid = str(ctx.guild.id)
    server_ratings = ratings.get(gid, {})
    if not server_ratings:
        return await ctx.send(embed=pink_embed(description="**No one rated the bot yet, Be the first with `/rate` 🎀**"))


    all_stars = [r["stars"] for r in server_ratings.values()]
    avg = sum(all_stars) / len(all_stars)


    e = pink_embed(title="✿ Bot ratings")
    e.add_field(name="average", value=f"{avg:.1f} ⭐ ({len(all_stars)} rating(s))", inline=False)


    # show the 5 most recent reviews that actually left a comment
    with_reviews = [r for r in server_ratings.values() if r.get("review")]
    with_reviews.sort(key=lambda r: r["at"], reverse=True)
    for r in with_reviews[:5]:
        e.add_field(name=f"{'⭐' * r['stars']} — {r['by']}", value=r["review"], inline=False)


    await ctx.send(embed=e)




# error handling so one bad command doesn't take the whole bot down


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send(embed=pink_embed(description="You don't have permission to use that one. 🎀"))
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send(embed=pink_embed(description="Couldn't find that member. 🥀"))
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(embed=pink_embed(description=f"Missing something there, check `{DEFAULT_PREFIX}help` for how to use it. 🎀"))
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        print(f"error in {ctx.command}: {error}")
        await ctx.send(embed=pink_embed(description="Something went wrong running that, try again in a sec. 🥀"))




if __name__ == "__main__":
    if not BOT_TOKEN or BOT_TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise SystemExit("Paste your bot token into the BOT_TOKEN variable near the top of this file, then run it again.")
    bot.run(BOT_TOKEN)