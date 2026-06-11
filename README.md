# KPK Marketing & Builders — Telegram Plot Bot

## Commands
- ADD Sector A, 212, 10 Marla, 2cr, Ali Bros, 0300-1234567, Corner plot
- SEARCH Sector A
- SEARCH 2cr
- ALL
- SOLD 5
- DELETE 5
- SUMMARY

## Deploy on Railway (Free)

1. Go to railway.app and sign up free
2. Click "New Project" → "Deploy from GitHub"
3. Upload these files or connect GitHub repo
4. Add environment variable: TOKEN = your bot token
5. Change in bot.py line 8: TOKEN = os.environ.get("TOKEN")
6. Deploy!

## Run Locally
pip install -r requirements.txt
python bot.py
