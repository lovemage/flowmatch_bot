# flowmatch_bot

Telegram helper bot for Flowmatch users.

## Features
- `/start`: one-message multilingual welcome (Chinese/English/Japanese), summary, and quick tutorial
- `/chatid`: return current chat ID immediately
- `/bind <code>`: bind Telegram chat ID to Flowmatch account through backend API
- `/help`: command reference

## Environment Variables
- `TELEGRAM_BOT_TOKEN` (required)
- `FLOWMATCH_BIND_API_URL` (optional, required for `/bind`)
- `FLOWMATCH_BIND_API_TOKEN` (optional, bearer token for bind API)

## Local Run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill env values
export TELEGRAM_BOT_TOKEN=...
export FLOWMATCH_BIND_API_URL=...
export FLOWMATCH_BIND_API_TOKEN=...
python bot.py
```

## Railway Deploy
1. Create a Railway project and connect this repository.
2. Add env vars in Railway:
   - `TELEGRAM_BOT_TOKEN`
   - `FLOWMATCH_BIND_API_URL` (if using `/bind`)
   - `FLOWMATCH_BIND_API_TOKEN` (if API requires auth)
3. Deploy. Railway will run `worker: python bot.py` from `Procfile`.

## Verify
- Send `/start` to verify multilingual welcome message.
- Send `/chatid` to verify Chat ID query.
- Send `/bind <code>` to verify account binding.
