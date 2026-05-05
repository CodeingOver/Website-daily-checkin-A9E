import os
import platform
import random
import re
import subprocess
import time
from datetime import datetime

import requests
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def random_sleep(min_sec=2, max_sec=5):
    """Random delay to mimic human behavior."""
    time.sleep(random.uniform(min_sec, max_sec))


def detect_chrome_version():
    """Detect the Chrome browser version on the system."""
    if platform.system() == "Windows":
        try:
            import winreg

            reg_paths = [
                r"SOFTWARE\Google\Chrome\BLBeacon",
                r"SOFTWARE\Chromium\BLBeacon",
                r"SOFTWARE\WOW6432Node\Google\Chrome\BLBeacon",
            ]
            for path in reg_paths:
                for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                    try:
                        with winreg.OpenKey(hive, path) as key:
                            version, _ = winreg.QueryValueEx(key, "version")
                            m = re.search(r"(\d+)", version)
                            if m:
                                major = int(m.group(1))
                                print(f"Detected Chrome version (registry): {major}")
                                return major
                    except Exception:
                        pass
        except Exception:
            pass

    for cmd in (
        ["chromium-browser", "--version"],
        ["chromium", "--version"],
        ["google-chrome", "--version"],
        ["chrome", "--version"],
    ):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                m = re.search(r"(\d+)\.\d+", result.stdout)
                if m:
                    major = int(m.group(1))
                    print(f"Detected Chrome version: {major}")
                    return major
        except Exception:
            pass

    print("Could not detect Chrome version; letting undetected-chromedriver handle it")
    return None


def detect_chrome_binary():
    """Find a suitable Chrome/Chromium binary on the system."""
    candidates = [
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
    ]
    for path in candidates:
        if os.path.exists(path):
            print(f"Detected browser binary: {path}")
            return path
    return None


class EndFieldCheckInSelenium:
    """Handle check-in via Selenium with email/password."""

    def __init__(self, email, password, headless=True):
        self.url = "https://game.skport.com/endfield/sign-in"
        self.email = email
        self.password = password
        self.headless = headless
        self.driver = None

    def setup_driver(self):
        """Initialize Chrome driver with undetected-chromedriver."""
        print("Stealth mode: Enabled")

        chrome_version = detect_chrome_version()

        chrome_options = uc.ChromeOptions()
        if self.headless:
            chrome_options.add_argument("--headless=new")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")

        width = random.randint(1366, 1920)
        height = random.randint(768, 1080)
        chrome_options.add_argument(f"--window-size={width},{height}")

        chrome_binary = detect_chrome_binary()
        if chrome_binary:
            chrome_options.binary_location = chrome_binary

        kwargs = {
            "options": chrome_options,
            "use_subprocess": platform.system() == "Windows",
        }
        if chrome_version:
            kwargs["version_main"] = chrome_version
            print(f"Using Chrome version: {chrome_version}")

        self.driver = uc.Chrome(**kwargs)
        print("Undetected ChromeDriver initialized successfully")

    def get_visible_elements(self, by, value):
        elements = self.driver.find_elements(by, value)
        visible = []
        for el in elements:
            try:
                if el.is_displayed() and el.is_enabled():
                    visible.append(el)
            except Exception:
                pass
        return visible

    def get_account_name(self):
        """Get the account name from the page after login."""
        try:
            username = self.driver.execute_script(
                """
                var serverDiv = document.querySelector('div[color="#292929ff"]');
                if (serverDiv) {
                    var parent = serverDiv.parentElement;
                    if (parent) {
                        var firstChild = parent.firstElementChild;
                        if (firstChild && firstChild !== serverDiv) {
                            return firstChild.innerText.trim();
                        }
                    }
                }
                return null;
                """
            )

            if username:
                print(f"Account name: {username}")
                return username

            try:
                server_el = self.driver.find_element(By.XPATH, '//div[@color="#292929ff"]')
                parent = server_el.find_element(By.XPATH, "..")
                for child in parent.find_elements(By.XPATH, "*"):
                    text = child.text.strip()
                    if text and text != server_el.text.strip():
                        print(f"Account name (fallback): {text}")
                        return text
            except Exception:
                pass

        except Exception as e:
            print(f"Could not get account name: {e}")

        return None

    def login(self):
        """Log in with email/password."""
        print(f"Navigate to: {self.url}")
        self.driver.get(self.url)

        wait = WebDriverWait(self.driver, 20)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form")))
        random_sleep(2, 4)

        email_candidates = self.get_visible_elements(By.CSS_SELECTOR, "input[name='email']")
        if not email_candidates:
            raise RuntimeError("Email input not found")
        email_input = email_candidates[0]

        # Find password and submit in the same form as email to avoid hidden tabs.
        parent_form = email_input.find_element(By.XPATH, "./ancestor::form[1]")
        password_input = parent_form.find_element(By.CSS_SELECTOR, "input[type='password']")
        submit_btn = parent_form.find_element(By.CSS_SELECTOR, "button[type='submit'],input[type='submit']")

        email_input.clear()
        email_input.send_keys(self.email)
        random_sleep(0.3, 0.8)

        password_input.clear()
        password_input.send_keys(self.password)
        random_sleep(0.5, 1.2)

        # Fallback to Enter if the button is covered by a layer.
        try:
            self.driver.execute_script("arguments[0].click();", submit_btn)
        except Exception:
            password_input.send_keys(Keys.ENTER)

        # Wait for the auth process to complete.
        start = time.time()
        while time.time() - start < 20:
            random_sleep(1, 2)
            name = self.get_account_name()
            if name:
                return name

        raise RuntimeError("Login failed or invalid credentials")

    def perform_check_in(self):
        """Perform login and check-in."""
        print(f"Start check-in: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            self.setup_driver()

            account_name = self.login()
            print(f"Login successful: {account_name}")

            print("Looking for check-in button (lottie-container)...")
            wait = WebDriverWait(self.driver, 15)

            try:
                check_in_button = wait.until(
                    EC.presence_of_element_located((By.ID, "lottie-container"))
                )
                print("Found check-in button")

                parent_div = check_in_button.find_element(By.XPATH, "..")

                try:
                    completed_overlay = parent_div.find_element(By.ID, "completed-overlay")
                    if completed_overlay:
                        print("Already checked in today")
                        return "already_checked", "Already checked in today", account_name
                except Exception:
                    print("Not checked in yet, continuing")

                self.driver.execute_script("arguments[0].scrollIntoView(true);", check_in_button)
                random_sleep(1, 2)

                print("Clicking check-in button...")
                self.driver.execute_script("arguments[0].click();", check_in_button)
                random_sleep(3, 5)

                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.ID, "completed-overlay"))
                    )
                    print("Check-in successful")
                    return "success", "Check-in successful", account_name
                except Exception:
                    page_text = self.driver.page_source.lower()
                    if "signed in successfully" in page_text:
                        return "success", "Check-in successful", account_name
                    return "failed", "Clicked but could not confirm result", account_name

            except Exception as e:
                return "failed", f"Check-in error: {str(e)}", account_name

        except Exception as e:
            print(f"Error: {str(e)}")
            if self.driver:
                self.driver.save_screenshot("error.png")
            return "failed", f"Error: {str(e)}", None

        finally:
            if self.driver:
                random_sleep(1, 2)
                try:
                    self.driver.quit()
                except Exception:
                    pass


def send_discord_notification(results):
    """Send summary notifications via Discord.

    results: list of (account_name, status, message)
    """
    bot_token = os.getenv("DISCORD_BOT_TOKEN", "")
    user_id = os.getenv("DISCORD_USER_ID", "")

    if not bot_token or not user_id:
        print("Missing Discord credentials, skipping notification")
        return

    emoji_map = {
        "success": "✅",
        "already_checked": "ℹ️",
        "failed": "❌",
    }

    message_map = {
        "Check-in successful": "Check-in successful",
        "Already checked in today": "Already checked in today",
        "Clicked but could not confirm result": "Clicked but could not confirm result",
    }

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [f"🎮 **Endfield Auto Check-in** | `{timestamp}`", ""]

    for account_name, status, message in results:
        emoji = emoji_map.get(status, "❓")
        display_message = message_map.get(message, message)
        lines.append(f"{emoji} **{account_name}**: {display_message}")

    total = len(results)
    success = sum(1 for _, s, _ in results if s in ("success", "already_checked"))
    failed = total - success
    lines.append("")
    lines.append(f"📊 Total: {total} | ✅ {success} success | ❌ {failed} failed")

    content = "\n".join(lines)

    try:
        dm_response = requests.post(
            "https://discord.com/api/v10/users/@me/channels",
            headers={
                "Authorization": f"Bot {bot_token}",
                "Content-Type": "application/json",
            },
            json={"recipient_id": user_id},
        )

        if dm_response.status_code == 200:
            channel_id = dm_response.json()["id"]
            msg_response = requests.post(
                f"https://discord.com/api/v10/channels/{channel_id}/messages",
                headers={
                    "Authorization": f"Bot {bot_token}",
                    "Content-Type": "application/json",
                },
                json={"content": content},
            )

            if msg_response.status_code == 200:
                print("Sent Discord notification")
            else:
                print(f"Message send error: {msg_response.status_code}")
        else:
            print(f"DM creation error: {dm_response.status_code}")

    except Exception as e:
        print(f"Discord notification error: {e}")


def collect_accounts():
    """Collect account list from environment variables.

    Supports:
      - GAME_EMAIL + GAME_PASSWORD
      - GAME_EMAIL_1 + GAME_PASSWORD_1, GAME_EMAIL_2 + GAME_PASSWORD_2, ...
    """
    accounts = []

    base_email = os.getenv("GAME_EMAIL", "").strip()
    base_password = os.getenv("GAME_PASSWORD", "").strip()
    if base_email and base_password:
        accounts.append((base_email, base_password))

    for i in range(1, 50):
        email = os.getenv(f"GAME_EMAIL_{i}", "").strip()
        password = os.getenv(f"GAME_PASSWORD_{i}", "").strip()
        if email and password:
            accounts.append((email, password))

    return accounts


def main():
    """Main function - supports multiple accounts."""
    print("=" * 60)
    print("ENDFIELD AUTO CHECK-IN (SELENIUM) - LOGIN WITH CREDENTIALS")
    print("=" * 60)

    is_github = os.getenv("GITHUB_ACTIONS") == "true"

    accounts = collect_accounts()
    if not accounts:
        print("No accounts found! Check GAME_EMAIL/GAME_PASSWORD secrets.")
        raise SystemExit(1)

    print(f"Total accounts: {len(accounts)}")

    results = []

    for idx, (email, password) in enumerate(accounts):
        print(f"\n{'=' * 60}")
        print(f"[{idx + 1}/{len(accounts)}] Processing account")
        print("=" * 60)

        checker = EndFieldCheckInSelenium(email=email, password=password, headless=is_github)
        status, message, detected_name = checker.perform_check_in()

        display_name = detected_name if detected_name else f"Account {idx + 1}"
        results.append((display_name, status, message))

        print(f"Result [{display_name}]: {status} - {message}")

        if idx < len(accounts) - 1:
            delay = random.uniform(5, 10)
            print(f"Sleeping {delay:.1f}s before next account...")
            time.sleep(delay)

    print(f"\n{'=' * 60}")
    print("SUMMARY RESULTS")
    print("=" * 60)
    for account_name, status, message in results:
        icon = {"success": "✅", "already_checked": "ℹ️", "failed": "❌"}.get(status, "❓")
        print(f"  {icon} {account_name}: {message}")

    success_count = sum(1 for _, s, _ in results if s in ("success", "already_checked"))
    fail_count = len(results) - success_count
    print(f"\nTotal: {len(results)} | Success: {success_count} | Failed: {fail_count}")

    send_discord_notification(results)

    print("\n" + "=" * 60)
    if fail_count == 0:
        print("All accounts completed!")
    else:
        print(f"{fail_count} accounts failed!")

    raise SystemExit(0)


if __name__ == "__main__":
    main()
