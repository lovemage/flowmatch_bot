# flowmatch_bot

Telegram helper bot for Flowmatch users to query their Telegram Chat ID directly.

## Features
- `/start`: introduction + return chat ID
- `/chatid`: return current chat ID immediately
- `/help`: command reference

## Local Run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set TELEGRAM_BOT_TOKEN
export TELEGRAM_BOT_TOKEN=... # or load from your env manager
python bot.py
```

## Railway Deploy
1. Create a new Railway project and link this repository.
2. Add env var: `TELEGRAM_BOT_TOKEN`.
3. Deploy. Railway will run the process from `Procfile` as a worker.

## Verify
- Open your bot in Telegram.
- Send `/chatid`.
- Copy the returned `Chat ID` into Flowmatch notification settings.
