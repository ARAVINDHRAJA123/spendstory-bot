# 🤖 SpendStory Bot

**Send a bank statement PDF to Telegram, get the dashboard summary back as a chat message.**

[![CI](https://img.shields.io/github/actions/workflow/status/ARAVINDHRAJA123/spendstory-bot/ci.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/ARAVINDHRAJA123/spendstory-bot/actions)
[![Zero install](https://img.shields.io/badge/User_setup-Zero-10b981?style=for-the-badge&logo=telegram&logoColor=white)](#why)

The ultimate zero-friction distribution for [SpendPattern (SpendStory)](https://spendpattern-616665622891.asia-south1.run.app):
no app, no browser tab, no PWA install — just send a PDF to a Telegram chat.

## Why

SpendStory already removed the "clone a repo, run a server" friction with a hosted PWA.
This removes the *next* layer: for someone who lives in Telegram, even opening a browser
tab is one step too many. The bot is a thin client of SpendStory's existing public API —
**no changes to SpendStory itself**, same privacy model (nothing stored), same 6-bank
auto-detection.

```
You:  [sends statement.pdf]
Bot:  📖 Reading your statement…
Bot:  📄 HDFC statement analysed

      💸 Money out: ₹2,33,398
      💰 Money in: ₹2,25,890
      📊 Net: -₹7,508
      🧾 Transactions: 332

      Top categories:
        • Finance & EMI: ₹2,37,041
        • Other Expense: ₹1,44,129

      ⚠️ 1 unusually large payment(s):
        • Rent Transfer: −₹86,000 (2026-04-01)

      Your statement was analysed in memory and has already
      been deleted — nothing is stored.
```

Password-locked statements: the bot asks for the password in chat, holds the PDF bytes
in memory only until you reply, then forwards both together — never written to disk.

## Status

Code-complete and unit-tested (formatting logic + a live smoke test against the real
deployed SpendStory API), but **not yet live-tested against Telegram itself** — that needs
a bot token from [@BotFather](https://t.me/BotFather), which wasn't set up in the session
this was built in.

## Run it

```bash
git clone https://github.com/ARAVINDHRAJA123/spendstory-bot.git
cd spendstory-bot
python3 -m venv venv && ./venv/bin/pip install -e .
export TELEGRAM_BOT_TOKEN=your-token-from-botfather
./venv/bin/spendstory-bot
```

## Stack

`python-telegram-bot` · `httpx` (calls the live SpendStory API — no BigQuery/pdfplumber
dependency needed here at all)

---

Built by [Aravindhraja R](https://github.com/ARAVINDHRAJA123) · analyses via
[SpendPattern](https://spendpattern-616665622891.asia-south1.run.app)
