# System Architecture Documentation

## 1. System Overview

The system logs into the Endfield daily check-in page using email/password, performs the check-in action, and sends a summarized report via Discord DM. The flow is designed to run on GitHub Actions or manually on a local machine.

## 2. Tech Stack

- Language: Python 3.11+
- Browser automation: Selenium 4, undetected-chromedriver
- HTTP client: requests
- CI/CD scheduler: GitHub Actions
- CI browser runtime: Google Chrome stable on Ubuntu 24.04; undetected-chromedriver manages the matching driver
- Notification channel: Discord Bot API v10

## 3. Folder Structure

```text
webdailycheckinA9E/
├─ .github/
│  └─ workflows/
│     ├─ daily-checkin.yml
│     └─ keep-alive.yml
├─ docs/
│  ├─ architecture.md
│  └─ CHANGELOG.md
├─ main.py
├─ requirements.txt
└─ README.md
```

Quick notes:

- `.github/workflows/daily-checkin.yml`: Defines the schedule and secret environment variables.
- `main.py`: Orchestrates login, check-in, and result aggregation.
- `docs/`: Technical documentation and change history.

## 4. Component Architecture

- Scheduler Layer: GitHub Actions triggers runs on schedule or manually.
- Automation Layer: Selenium + undetected-chromedriver controls the web flow.
- Business Layer: Login, check-in status, multi-account handling.
- Notification Layer: Sends success/failure summaries via Discord API.

## 5. Data Flow

1. Workflow or user starts `main.py`.
2. The app reads account environment variables (`GAME_EMAIL*`, `GAME_PASSWORD*`).
3. Each account opens a separate browser session.
4. The system fills email/password and submits login.
5. After login, it finds the check-in button and clicks it.
6. Results from each account are aggregated into a single report.
7. The report is sent to the user via Discord DM.

## 6. Security Mechanisms

- No credentials are hard-coded in the repository.
- GitHub Secrets store email/password in CI.
- Discord credentials are isolated from business logic.
- Only status information is sent, never passwords.

## 7. Core APIs/Routes

- `https://game.skport.com/endfield/sign-in`: Login and check-in page.
- `POST https://discord.com/api/v10/users/@me/channels`: Create DM channel.
- `POST https://discord.com/api/v10/channels/{channel_id}/messages`: Send report.

## 8. Visual Diagrams (Mermaid.js)

### 8.1 High-level flowchart

```mermaid
graph TD
    A[GitHub Actions or Local Run] --> B[main.py]
    B --> C[Read GAME_EMAIL/GAME_PASSWORD]
    B --> D[Selenium + Undetected ChromeDriver]
    D --> E[Endfield Sign-in Page]
    E --> F[Login succeeded]
    F --> G[Perform check-in]
    G --> H[Aggregate results]
    H --> I[Discord Bot API]
    I --> J[Discord DM recipient]
```

### 8.2 Main flow sequence diagram

```mermaid
sequenceDiagram
    participant S as Scheduler/Runner
    participant M as main.py
    participant W as Endfield Website
    participant D as Discord API

    S->>M: Run script on schedule or manually
    M->>M: Read account list from ENV
    loop For each account
        M->>W: Open sign-in page
        M->>W: Enter email + password and submit
        W-->>M: Return login status
        M->>W: Find and click check-in button
        W-->>M: Return check-in status
    end
    M->>D: Send aggregated report
    D-->>M: Confirm success
```

### 8.3 Runtime data ER diagram

```mermaid
erDiagram
    ACCOUNT ||--o{ CHECKIN_RESULT : creates
    RUN ||--o{ CHECKIN_RESULT : includes

    ACCOUNT {
        string email
        string display_name
    }

    RUN {
        string run_id
        datetime started_at
    }

    CHECKIN_RESULT {
        string status
        string message
        datetime checked_at
    }
```
