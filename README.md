# Discord SMS Notification Bot

A Discord bot that monitors messages and sends SMS notifications via email gateway when you're mentioned or certain keywords appear.

## Features

- **Direct Mention Detection**: Notifies you when someone @mentions your user
- **Broadcast Detection**: Alerts on `@everyone` and `@here` mentions
- **Keyword Detection**: Finds "george" as a standalone word (won't trigger on "gorgeous" or "georgette")
- **SMS via Email Gateway**: Uses Gmail SMTP to send texts to your phone

## Setup

### 1. Create a Discord Bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application** and give it a name
3. Go to **Bot** in the left sidebar
4. Click **Reset Token** and copy your bot token
5. Enable **Message Content Intent** under Privileged Gateway Intents
6. Go to **OAuth2 > URL Generator**
7. Select scopes: `bot`
8. Select permissions: `Read Messages/View Channels`, `Read Message History`
9. Copy the generated URL and open it to invite the bot to your server

### 2. Get Your Discord User ID

1. Open Discord and go to **User Settings > Advanced**
2. Enable **Developer Mode**
3. Right-click your username anywhere and select **Copy User ID**

### 3. Create a Gmail App Password

> ⚠️ **Do NOT use your regular Gmail password!**

1. Go to [Google Account App Passwords](https://myaccount.google.com/apppasswords)
2. You may need to enable 2-Step Verification first
3. Create a new app password (select "Mail" and "Other")
4. Copy the 16-character code (spaces are fine)

### 4. Find Your SMS Gateway

Use your phone number + carrier domain:

| Carrier | Gateway Format |
|---------|---------------|
| Verizon | `1234567890@vtext.com` |
| AT&T | `1234567890@txt.att.net` |
| T-Mobile | `1234567890@tmomail.net` |
| Sprint | `1234567890@messaging.sprintpcs.com` |
| US Cellular | `1234567890@email.uscc.net` |

### 5. Configure Environment Variables

Copy `env.example` to `.env` and fill in your values:

```bash
cp env.example .env
```

Edit `.env`:
```env
DISCORD_TOKEN=your_bot_token_here
MY_USER_ID=123456789012345678
SENDER_EMAIL=your.email@gmail.com
APP_PASSWORD=xxxx xxxx xxxx xxxx
RECIPIENT_SMS_GATEWAY=1234567890@vtext.com
```

### 6. Install & Run

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the bot
python bot.py
```

## How It Works

The bot monitors all messages in servers it's added to and checks for:

1. **Your @mention**: If someone types `@YourName`
2. **Broadcast mentions**: `@everyone` or `@here`
3. **Your name in text**: The word "george" (case-insensitive, whole word only)

When triggered, it sends an SMS containing:
- Channel name
- Author's display name  
- Message content

## Free 24/7 Hosting Options

- **Railway.app**: Free tier available, easy deployment
- **Render.com**: Free tier with some limitations
- **Replit**: Free hosting with always-on (paid feature)
- **Oracle Cloud Free Tier**: Always-free VPS option
- **Home Raspberry Pi**: Run it locally 24/7

## Troubleshooting

### Bot isn't responding
- Ensure **Message Content Intent** is enabled in Discord Developer Portal
- Check that the bot has permission to read messages in the channels

### SMS not sending
- Verify your Gmail App Password (not your regular password)
- Check that "Less secure app access" isn't blocking you
- Try sending a test email to your SMS gateway manually first

### "george" not detected
- The regex uses word boundaries (`\bgeorge\b`) so it only matches the standalone word
- Won't match: "gorgeous", "georgette", "George's" (possessive works!)

