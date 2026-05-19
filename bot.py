import discord
import os
import asyncio
from dotenv import load_dotenv
import responses

load_dotenv()
TOKEN = os.getenv('DISCORD_BOT_TOKEN')
OWNER_ID = os.getenv('OWNER_ID') # Needs to be an int later

async def send_message(message, user_message, is_private):
    try:
        # Show typing indicator while generating response
        async with message.channel.typing():
            response = responses.handle_response(user_message, message.author.name)
            
        if is_private:
            await message.author.send(response)
        else:
            await message.channel.send(response)
    except Exception as e:
        print(f"Send message error: {e}")

async def send_uptime_message(client):
    # Wait for 3 days (3 * 24 * 60 * 60 seconds = 259200)
    await asyncio.sleep(259200)
    
    if not OWNER_ID:
        print("OWNER_ID not set. Cannot send uptime message.")
        return
        
    try:
        owner = await client.fetch_user(int(OWNER_ID))
        if owner:
            await owner.send("Yo, you gotta refresh the Katabump server bruh, I've been up for 3 days and still gotta teach idiots")
            print("Successfully sent 3-day uptime message to owner.")
    except Exception as e:
        print(f"Failed to send uptime message to owner: {e}")

def run_discord_bot():
    if not TOKEN:
        print("DISCORD_BOT_TOKEN is missing. Bot cannot start.")
        return

    intents = discord.Intents.default()
    intents.message_content = True
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Beating up idiots')
        )
        print(f'{client.user} has connected to Discord!')
        
        # Start the 3-day background task
        client.loop.create_task(send_uptime_message(client))

    @client.event
    async def on_message(message):
        # Ignore our own messages
        if message.author == client.user:
            return

        user_message = message.content
        is_private = isinstance(message.channel, discord.DMChannel)

        # Logic for mentioning
        bot_mentioned = client.user in message.mentions

        if is_private:
            # In DMs, reply to every message
            await send_message(message, user_message, is_private=True)
            return
            
        if bot_mentioned:
            # Check if the mention is the VERY FIRST thing in the message
            # discord.py represents mentions like <@123456789> or <@!123456789>
            mention_str = f'<@{client.user.id}>'
            mention_str_nick = f'<@!{client.user.id}>'
            
            if user_message.startswith(mention_str) or user_message.startswith(mention_str_nick):
                # Strip the mention from the start so the AI doesn't get confused
                clean_message = user_message.replace(mention_str, '', 1).replace(mention_str_nick, '', 1).strip()
                # Handle edge case where message is JUST the ping
                if not clean_message:
                    clean_message = "Hello!"
                    
                await send_message(message, clean_message, is_private=False)
                return

    client.run(TOKEN)