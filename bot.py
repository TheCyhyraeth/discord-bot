import discord
from discord.ext import commands, tasks
import os
from dotenv import load_dotenv
import asyncio

# Load environment variables
load_dotenv()

# Configure bot with proper intents
intents = discord.Intents.default()
intents.message_content = True  # Required for reading message content

# Create bot instance
bot = discord.Bot(
    command_prefix='!',  # Fallback prefix for hybrid commands
    intents=intents,
    description="A helpful Discord bot built with py-cord"
)

@bot.event
async def on_ready():
    """Event that runs when the bot is ready"""
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    
    # Set custom status
    activity = discord.Game(name="Waiting for GTA VI")
    await bot.change_presence(activity=activity)
    
    # Start the weekly ping task
    try:
        weekly_ping.start()
    except RuntimeError:
        pass  # Task already running

@bot.slash_command(name="ping", description="Check the bot's latency")
async def ping(ctx):
    """Simple ping command to test bot responsiveness"""
    latency = round(bot.latency * 1000)
    await ctx.respond(f"🏓 Pong! Latency: {latency}ms")

@bot.slash_command(name="info", description="Get information about the bot")
async def info(ctx):
    """Display bot information"""
    embed = discord.Embed(
        title="Bot Information",
        description="A Discord bot built with py-cord",
        color=discord.Color.blue()
    )
    embed.add_field(name="Guilds", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="Users", value=str(len(bot.users)), inline=True)
    embed.add_field(name="Latency", value=f"{round(bot.latency * 1000)}ms", inline=True)
    embed.set_footer(text="Made with py-cord")
    
    await ctx.respond(embed=embed)

@bot.slash_command(name="hello", description="Say hello to the bot")
async def hello(ctx, name: str = ""):
    """Greet a user"""
    if name:
        await ctx.respond(f"Hello, {name}! 👋")
    else:
        await ctx.respond(f"Hello, {ctx.author.mention}! 👋")

@tasks.loop(hours=168)  # 168 hours = 1 week
async def weekly_ping():
    """Send weekly ping message to the log channel"""
    await bot.wait_until_ready()  # Wait until bot is ready
    
    for guild in bot.guilds:
        # Look for channel named "bizim-botun-logları"
        channel = None
        for ch in guild.channels:
            if hasattr(ch, 'name') and ch.name == "bizim-botun-logları":
                channel = ch
                break
        
        if channel and hasattr(channel, 'send'):
            try:
                # Execute the ping command and send the result
                latency = round(bot.latency * 1000)
                await channel.send(f"🏓 Weekly Auto-Ping! Latency: {latency}ms")
                print(f"Sent weekly ping command result to {channel.name} in {guild.name}")
            except Exception as e:
                print(f"Failed to send message to {channel.name}: {e}")

@weekly_ping.before_loop
async def before_weekly_ping():
    await bot.wait_until_ready()

@bot.event
async def on_application_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.respond(f"Command is on cooldown. Try again in {round(error.retry_after, 2)} seconds.", ephemeral=True)
    else:
        print(f"An error occurred: {error}")
        await ctx.respond("An error occurred while processing the command.", ephemeral=True)

# Run the bot
if __name__ == "__main__":
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("ERROR: DISCORD_TOKEN not found in environment variables!")
        print("Please set your Discord bot token in the environment variables.")
        print("Available environment variables:")
        for key in os.environ:
            if 'DISCORD' in key.upper():
                print(f"  {key}")
    else:
        print("Discord token found, attempting to connect...")
        try:
            bot.run(token)
        except discord.LoginFailure:
            print("ERROR: Invalid Discord token!")
            print("Please check that your Discord token is correct.")
            print("Token should start with 'MTA' or similar and be about 59+ characters long.")
        except Exception as e:
            print(f"ERROR: Failed to start bot - {e}")