# CHANGELOG

## Goal

Track the project's major changes by date.

### 2026-03-19

- Switched authentication from cookies to email/password login.
- Updated `main.py` to support `GAME_EMAIL`, `GAME_PASSWORD`, and indexed accounts.
- Removed the cookie-loading flow and related cookie-expiration errors.
- Updated `.github/workflows/daily-checkin.yml` to use the new login secrets.
- Removed `cookie-helper.html` because it is no longer used.
- Replaced the manual script from `test/test_cookies.py` to `test/test_login.py`.
- Added `README.md` and `docs/architecture.md` to reflect the new architecture.
- Standardized Discord messages to Vietnamese with diacritics for readability.

### 2026-05-01

- Fixed the GitHub Actions workflow to use the preinstalled Google Chrome on the runner instead of installing `chromium-browser`, avoiding snap issues on Ubuntu 24.04.
- Updated `main.py` and `test/test_login.py` to auto-detect the correct Chrome/Chromium binary on Linux.
- Synced `docs/architecture.md` with the updated browser runtime in CI.
- Adjusted the Google Chrome key step to non-interactive mode (`gpg --batch --yes`) to avoid `/dev/tty` errors in GitHub Actions.
