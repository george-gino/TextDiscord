"""
Discord Bot - SMS Notification System
Monitors messages and sends SMS alerts via email gateway when triggered.
"""

import os
import re
import ssl
import smtplib
import threading
import discord
from flask import Flask
from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================
# CONFIGURATION - Set these in your .env file or environment
# ============================================================
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
MY_USER_ID = int(os.getenv("MY_USER_ID", "0"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")
RECIPIENT_SMS_GATEWAY = os.getenv("RECIPIENT_SMS_GATEWAY")

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465

# Regex pattern for "george" as a standalone word (case-insensitive)
GEORGE_PATTERN = re.compile(r'\bgeorge\b', re.IGNORECASE)

# ============================================================
# FLASK HEALTHCHECK SERVER (for Render web service pings)
# ============================================================
app = Flask(__name__)


@app.route("/")
def healthcheck():
    return "I am alive"


def run_healthcheck_server():
    # Bind to 0.0.0.0:10000 for Render
    app.run(host="0.0.0.0", port=10000)


def send_sms_notification(channel_name: str, author_name: str, message_content: str) -> bool:
    """
    Send an SMS notification via email gateway using Gmail SMTP.
    
    Args:
        channel_name: The name of the Discord channel
        author_name: The username of the message author
        message_content: The content of the message
        
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        # Create the email message
        msg = EmailMessage()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECIPIENT_SMS_GATEWAY
        msg["Subject"] = "Discord Alert"
        
        # Format the SMS body
        body = f"#{channel_name}\n{author_name}: {message_content}"
        
        # Truncate if too long for SMS (160 chars standard, but most gateways allow more)
        if len(body) > 300:
            body = body[:297] + "..."
        
        msg.set_content(body)
        
        # Create secure SSL context and send
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)
        
        print(f"[SMS SENT] To: {RECIPIENT_SMS_GATEWAY}")
        return True
        
    except Exception as e:
        print(f"[SMS ERROR] Failed to send: {e}")
        return False


def should_notify(message: discord.Message) -> tuple[bool, str]:
    """
    Check if a message should trigger a notification.
    
    Args:
        message: The Discord message to check
        
    Returns:
        Tuple of (should_notify, reason)
    """
    # Check 1: Am I specifically mentioned?
    if any(user.id == MY_USER_ID for user in message.mentions):
        return True, "direct mention"
    
    # Check 2: Does the message mention @everyone or @here?
    if message.mention_everyone:
        return True, "@everyone/@here"
    
    # Check 3: Does the message contain "george" as a standalone word?
    if GEORGE_PATTERN.search(message.content):
        return True, "name mentioned"
    
    return False, ""


# ============================================================
# DISCORD BOT SETUP
# ============================================================

# Enable required intents
intents = discord.Intents.default()
intents.message_content = True  # Required to read message content
intents.messages = True
intents.guilds = True

# Create the bot client
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    """Called when the bot successfully connects to Discord."""
    print("=" * 50)
    print(f"Bot is online as: {client.user}")
    print(f"Monitoring for User ID: {MY_USER_ID}")
    print(f"SMS Gateway: {RECIPIENT_SMS_GATEWAY}")
    print("=" * 50)


@client.event
async def on_message(message: discord.Message):
    """Called whenever a message is sent in a server the bot can see."""
    
    # Don't respond to the bot's own messages
    if message.author.id == client.user.id:
        return
    
    # Skip DMs (only monitor server messages)
    if message.guild is None:
        return
    
    # Check if this message should trigger a notification
    notify, reason = should_notify(message)
    
    if notify:
        channel_name = message.channel.name if hasattr(message.channel, 'name') else "DM"
        author_name = message.author.display_name
        
        print(f"[ALERT] {reason} in #{channel_name} by {author_name}")
        print(f"[CONTENT] {message.content[:100]}...")
        
        # Send SMS notification
        send_sms_notification(
            channel_name=channel_name,
            author_name=author_name,
            message_content=message.content
        )


def main():
    """Main entry point - validate config and start the bot."""
    # Validate configuration
    missing = []
    if not DISCORD_TOKEN:
        missing.append("DISCORD_TOKEN")
    if not MY_USER_ID or MY_USER_ID == 0:
        missing.append("MY_USER_ID")
    if not SENDER_EMAIL:
        missing.append("SENDER_EMAIL")
    if not APP_PASSWORD:
        missing.append("APP_PASSWORD")
    if not RECIPIENT_SMS_GATEWAY:
        missing.append("RECIPIENT_SMS_GATEWAY")
    
    if missing:
        print("ERROR: Missing required environment variables:")
        for var in missing:
            print(f"  - {var}")
        print("\nPlease set these in your .env file or environment.")
        return
    
    print("Starting Discord SMS Notification Bot...")

    # Start Flask server in a separate thread
    server_thread = threading.Thread(target=run_healthcheck_server, daemon=True)
    server_thread.start()

    # Start Discord bot (keep as the final blocking call)
    client.run(DISCORD_TOKEN)


if __name__ == "__main__":
    main()
