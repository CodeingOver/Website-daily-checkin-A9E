# Endfield Daily Check-in (Selenium)

Automates daily check-ins for **Arknights: Endfield** (game.skport.com). It runs on **GitHub Actions** or locally, supports multiple accounts, and can send a Discord DM summary.

## Features

- Login with email/password (no cookies).
- Multiple accounts in one run (up to 49 extra pairs).
- Runs on GitHub Actions or locally.
- Discord DM summary after each run.
- Optional keep-alive workflow to keep Actions from going inactive.

## Requirements

- Python 3.11+
- Google Chrome/Chromium installed locally when running on your machine.

## Local setup

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows PowerShell:
. .venv/Scripts/Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

2. Set environment variables:

```powershell
$env:GAME_EMAIL="your_email@example.com"
$env:GAME_PASSWORD="your_password"
$env:DISCORD_BOT_TOKEN="your_discord_bot_token"
$env:DISCORD_USER_ID="your_discord_user_id"
```

```bash
export GAME_EMAIL="your_email@example.com"
export GAME_PASSWORD="your_password"
export DISCORD_BOT_TOKEN="your_discord_bot_token"
export DISCORD_USER_ID="your_discord_user_id"
```

3. Run the script:

```bash
python main.py
```

## Multiple accounts

Use indexed pairs to add more accounts:

- `GAME_EMAIL_1`, `GAME_PASSWORD_1`
- `GAME_EMAIL_2`, `GAME_PASSWORD_2`
- `GAME_EMAIL_3`, `GAME_PASSWORD_3`

The script scans up to 49 additional account pairs.

## GitHub Actions secrets

In repository **Settings → Secrets and variables → Actions**, create:

- `GAME_EMAIL`, `GAME_PASSWORD`
- (Optional) `GAME_EMAIL_1`, `GAME_PASSWORD_1`, ...
- `DISCORD_BOT_TOKEN`, `DISCORD_USER_ID`

## Workflow schedule

The schedule is defined in `.github/workflows/daily-checkin.yml`:

```yaml
schedule:
  - cron: "30 0 * * *"  # 00:30 UTC = 07:30 Vietnam time
```

Update the cron expression as needed. To run manually, use **Actions → Endfield Daily Check-in → Run workflow**.

## Project structure

```
.
├── main.py                          # Main check-in script
├── requirements.txt                 # Python dependencies
├── docs/
│   ├── architecture.md              # System architecture
│   └── CHANGELOG.md                 # Change log
└── .github/
    └── workflows/
        ├── daily-checkin.yml        # Scheduled check-in workflow
        └── keep-alive.yml           # Repo keep-alive workflow
```

## Notes

- Do not store credentials in the repository. Always use environment variables or GitHub Secrets.
- If login selectors change on the website, update `main.py` accordingly.
