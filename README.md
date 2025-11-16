# Telegram LLM Bot

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--5--mini%20%7C%20GPT--5.1-orange.svg)

A Telegram bot powered by OpenAI GPT-5-mini for text conversations and GPT-5.1 for image analysis. Features conversation history, token usage tracking, and HTML-formatted responses.

## Features

- 💬 Text conversations with GPT-5-mini
- 📷 Image analysis with GPT-5.1
- 💾 Conversation history (last 4 message pairs)
- 📊 Token usage tracking with daily limits
- 🔒 Single-user access control
- 🎨 HTML-formatted responses with code highlighting
- ⚠️ Token limit warnings

## Installation

1. Clone the repository or download the files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

4. Fill in the `.env` file:
```
API=your_openai_api_key_here
BOT_TOKEN=your_telegram_bot_token_here
ID=your_telegram_user_id_here
```

## Getting API Keys

### OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy it to the `.env` file as `API`

### Telegram Bot Token
1. Find [@BotFather](https://t.me/BotFather) in Telegram
2. Send `/newbot` command and follow the instructions
3. Copy the received token to the `.env` file as `BOT_TOKEN`

### Telegram User ID
1. Find [@userinfobot](https://t.me/userinfobot) in Telegram
2. Send it any message
3. The bot will return your ID - add it to the `.env` file as `ID`

## Usage

1. Run the bot:
```bash
python tg-llm-bot.py
```

2. In Telegram, send text messages to the bot for conversations
3. Send photos to the bot for image analysis

## Features Details

### Text Conversations
- Uses GPT-5-mini model
- Maintains conversation history (last 4 message pairs)
- Automatically formats code blocks in HTML
- Splits long responses into multiple messages if needed

### Image Analysis
- Uses GPT-5.1 vision model
- Analyzes images sent to the bot
- Shows token usage for each image analysis
- Separate token limit for image processing (240,000 tokens)

### Token Tracking
- Tracks daily token usage
- Warning at 2,400,000 tokens
- Daily limit: 2,500,000 tokens
- Image analysis limit: 240,000 tokens
- Usage data stored in JSON files

## Important Notes

- The bot is designed for single-user use (one Telegram user ID)
- Conversation history is stored in memory (resets on bot restart)
- Token usage is tracked in `token_usage.json` and `image_token_usage.json`
- Token counters reset manually (delete JSON files to reset)
- The bot uses HTML parse mode for formatted responses

## Security

⚠️ **IMPORTANT**: 
- Never publish the `.env` file with real API keys and tokens in public repositories!
- Keep your OpenAI API key secure - it has billing associated with it
- The bot only responds to the authorized user ID specified in `.env`

## Requirements

- Python 3.8+
- aiogram 3.0.0+
- openai 1.0.0+
- tiktoken 0.5.0+
- python-dotenv 1.0.0+

## Cost Considerations

This bot uses OpenAI API which has usage-based pricing:
- GPT-5-mini: Lower cost per token
- GPT-5.1: Higher cost, used for image analysis
- Monitor your usage in OpenAI dashboard
- Token limits in the bot help prevent unexpected costs

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

