import discord
import requests
import os
import random
import string
from keep_alive import keep_alive

TOKEN = os.environ["TOKEN"]

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

def is_available(username):
    url = f"https://www.twitch.tv/{username}"
    response = requests.get(url, allow_redirects=False)
    return response.status_code == 404

def generate_username(length):
    """Generate a random username of a given length using lowercase letters"""
    return ''.join(random.choices(string.ascii_lowercase, k=length))

@client.event
async def on_ready():
    print(f"Bot is online as {client.user}")

@client.event
async def on_message(message):
    if message.author.bot:
        return

    if message.content.startswith("!check"):
        parts = message.content.split()
        if len(parts) < 2:
            await message.channel.send(
                "Usage: `!check <length>letter <number>` (e.g., !check 4letter 5)"
            )
            return
        
        # Parse length
        arg = parts[1].lower()
        if not arg.endswith("letter") or not arg[0].isdigit():
            await message.channel.send(
                "Usage: `!check <length>letter <number>` (e.g., !check 4letter 5)"
            )
            return
        
        length = int(arg[0])

        # Parse number of usernames (default 5)
        if len(parts) >= 3 and parts[2].isdigit():
            num_usernames = int(parts[2])
        else:
            num_usernames = 5

        await message.channel.send(
            f"Searching for {num_usernames} available {length}-letter Twitch usernames..."
        )

        found = []
        tries = 0
        max_tries = 1000  # Avoid infinite loops

        while len(found) < num_usernames and tries < max_tries:
            username = generate_username(length)
            if is_available(username) and username not in found:
                found.append(username)
            tries += 1

        if found:
            await message.channel.send("✅ Available usernames: " + ", ".join(found))
        else:
            await message.channel.send(
                "❌ Could not find available usernames. Try again!"
            )

if __name__ == "__main__":
    keep_alive()
    client.run(TOKEN)
