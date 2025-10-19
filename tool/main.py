import os
import random
import string
import time
import requests
import threading
import base64
import socket
import hashlib
import yt_dlp
import qrcode
import pyperclip
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime
from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, FloatPrompt
from rich.layout import Layout
from rich.text import Text
from colorama import init
import webbrowser

init(autoreset=True)
console = Console()

# APIs
DISCORD_API = "https://discord.com/api/v10"
IP_API = "http://ip-api.com/json/"
CURRENCY_API = "https://api.exchangerate-api.com/v4/latest/USD"
CRYPTO_API = "https://api.coingecko.com/api/v3/simple/price"
NUMVERIFY_API = "http://apilayer.net/api/validate"  # Free phone validation API (add access_key if needed)

# 100 common names for realistic emails
FIRST_NAMES = ["John", "Jane", "Mike", "Sarah", "David", "Emily", "Chris", "Lisa", "Tom", "Anna", "Mark", "Laura", "Steve", "Kelly", "Paul", "Michelle", "Brian", "Jessica", "Kevin", "Amanda", "James", "Ashley", "Robert", "Jennifer", "Michael", "Elizabeth", "William", "Mary", "Richard", "Patricia", "Joseph", "Linda", "Thomas", "Barbara", "Charles", "Susan", "Christopher", "Jessica", "Daniel", "Sarah", "Matthew", "Karen", "Anthony", "Nancy", "Donald", "Betty", "Mark", "Helen", "Paul", "Sandra", "Steven", "Donna", "Andrew", "Carol", "Joshua", "Ruth", "Kenneth", "Sharon", "Douglas", "Michelle", "Carl", "Laura", "Ronald", "Sarah", "Jerry", "Kimberly", "Dennis", "Deborah", "Walter", "Carolyn", "Harold", "Janet", "Roy", "Catherine", "Arthur", "Frances", "Lawrence", "Joyce", "Philip", "Evelyn", "Albert", "Juanita", "Ralph", "Christine", "Wayne", "Marie", "Louis", "Gloria", "Joe", "Kathleen", "Billy", "Frances", "Bruce", "Joan", "Willie", "Evelyn", "Eugene", "Judith", "Russell", "Megan", "Earl", "Cheryl", "Jack", "Jacqueline", "Terry", "Marilyn", "Henry", "Kathleen", "Willie", "Frances", "Bruce", "Joan"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker", "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy", "Cook", "Rogers", "Gutierrez", "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey", "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox", "Ward", "Richardson", "Watson", "Brooks", "Kelly", "Sanders", "Price", "Bennett", "Wood", "Barnes", "Ross", "Henderson", "Coleman", "Jenkins", "Perry", "Powell", "Long", "Patterson", "Hughes", "Flores", "Washington", "Butler", "Simmons", "Foster", "Gonzales", "Bryant", "Alexander", "Russell", "Griffin"]

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def generate_nitro():
    """Generate multiple Nitro codes continuously with live updates - no limit."""
    codes = []  # No limit, but display last 50 for performance

    def nitro_gen():
        while True:
            # Generate 5 codes per cycle
            for _ in range(5):
                code = '-'.join(''.join(random.choices(string.ascii_uppercase + string.digits, k=5)) for _ in range(4))
                codes.append(f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} | {code}")
                if len(codes) > 1000:  # Keep in memory up to 1000, but no hard stop
                    codes.pop(0)
            time.sleep(0.5)

    def get_table():
        table = Table(title="Nitro Generator", style="green", border_style="bright_green")
        table.add_column("Time", style="cyan", width=15)
        table.add_column("Code", style="magenta")
        for code in codes[-50:]:  # Show last 50
            ts, cd = code.split(" | ", 1)
            table.add_row(ts, cd)
        return Panel(table, border_style="bright_green", title="[blink]Generating Continuously - Press Ctrl+C to Stop[/blink]")

    thread = threading.Thread(target=nitro_gen, daemon=True)
    thread.start()
    try:
        with Live(get_table(), console=console, refresh_per_second=4):
            input("Press Enter to stop...\n")  # Wait for input
    except KeyboardInterrupt:
        console.print("[red]Stopped![/red]")

def check_discord_token():
    """Validate Discord token and copy to clipboard - fixed for 401 errors."""
    token = Prompt.ask("Enter Discord Token")
    headers = {"Authorization": token, "Content-Type": "application/json"}  # Fixed: use token directly
    with Progress(SpinnerColumn(), TextColumn("[green]Validating..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.get(f"{DISCORD_API}/users/@me", headers=headers, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 200:
                user = resp.json()
                result = f"Valid Token!\nUsername: {user['username']}#{user['discriminator']}\nID: {user['id']}\nEmail: {user.get('email', 'Not verified')}"
                pyperclip.copy(token)
                console.print(Panel(result, title="Token Valid", border_style="bright_green"))
            elif resp.status_code == 401:
                console.print(Panel("401 Error: Invalid token. Check if it's a user token (starts with mfa. or base64) or bot token (add 'Bot ' prefix). Regenerate if needed.", title="Error 401", border_style="red"))
            else:
                console.print(Panel(f"Error {resp.status_code}: {resp.text}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Connection Error: {e}", title="Error", border_style="red"))

def download_youtube():
    """Download YouTube video or audio."""
    url = Prompt.ask("Enter YouTube URL")
    choice = Prompt.ask("Download [v]ideo or [a]udio?", choices=["v", "a"], default="v")
    ydl_opts = {'format': 'best' if choice == 'v' else 'bestaudio/best', 'outtmpl': '%(title)s.%(ext)s'}
    with Progress(SpinnerColumn(), TextColumn("[green]Downloading..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            progress.update(task, completed=1)
            console.print(Panel("Download Complete", title="YouTube Downloader", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def generate_password():
    """Generate a secure password and copy to clipboard."""
    length = IntPrompt.ask("Password length", default=16)
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    pw = ''.join(random.choice(chars) for _ in range(length))
    pyperclip.copy(pw)
    console.print(Panel(f"Password: {pw} (Copied to clipboard)", title="Password Generator", border_style="bright_green"))

def generate_qr():
    """Generate QR code from text and save."""
    text = Prompt.ask("Enter text for QR code")
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(text)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save("qr_code.png")
    console.print(Panel("QR Code saved as qr_code.png", title="QR Code Generator", border_style="bright_green"))

def ip_info_lookup():
    """Fetch IP information."""
    ip = Prompt.ask("Enter IP address", default="")
    url = f"http://ip-api.com/json/{ip}" if ip else IP_API
    with Progress(SpinnerColumn(), TextColumn("[green]Fetching..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.get(url, timeout=10).json()
            progress.update(task, completed=1)
            if resp['status'] == 'success':
                table = Table(title="IP Info", style="green", border_style="bright_green")
                table.add_column("Field", style="cyan")
                table.add_column("Value", style="magenta")
                for k, v in resp.items():
                    table.add_row(k, str(v))
                console.print(Panel(table, border_style="bright_green"))
            else:
                console.print(Panel("Failed to fetch IP info", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def currency_converter():
    """Convert between fiat currencies."""
    with Progress(SpinnerColumn(), TextColumn("[green]Fetching Rates..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.get(CURRENCY_API, timeout=10).json()
            rates = resp['rates']
            progress.update(task, completed=1)
            amount = FloatPrompt.ask("Enter amount", default=1.0)
            from_curr = Prompt.ask("From (e.g., USD, GBP, EUR)", default="USD").upper()
            to_curr = Prompt.ask("To (e.g., USD, GBP, EUR)", default="EUR").upper()
            if from_curr == "USD":
                result = amount * rates.get(to_curr, 1)
            else:
                result = amount / rates.get(from_curr, 1) * rates.get(to_curr, 1)
            console.print(Panel(f"{amount} {from_curr} = {result:.2f} {to_curr}", title="Currency Converter", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def crypto_converter():
    """Convert cryptocurrencies to fiat."""
    with Progress(SpinnerColumn(), TextColumn("[green]Fetching Rates..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            coins = ["bitcoin", "ethereum", "litecoin", "ripple"]
            params = {"ids": ",".join(coins), "vs_currencies": "usd,gbp,eur"}
            resp = requests.get(CRYPTO_API, params=params, timeout=10).json()
            progress.update(task, completed=1)
            coin = Prompt.ask("Crypto (BTC, ETH, LTC, XRP)", default="BTC").lower()
            coin_map = {"btc": "bitcoin", "eth": "ethereum", "ltc": "litecoin", "xrp": "ripple"}
            amount = FloatPrompt.ask("Enter amount", default=1.0)
            to_curr = Prompt.ask("To (USD, GBP, EUR)", default="USD").lower()
            rate = resp.get(coin_map.get(coin, ""), {}).get(to_curr, 1)
            result = amount * rate
            console.print(Panel(f"{amount} {coin.upper()} = {result:.2f} {to_curr.upper()}", title="Crypto Converter", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def server_nuker():
    """Create multiple channels with random numbers and send a message."""
    server_id = Prompt.ask("Enter Server ID")
    token = Prompt.ask("Enter Bot Token")
    base_name = Prompt.ask("Enter base channel name")
    message = Prompt.ask("Enter message to send in each channel")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    channel_count = IntPrompt.ask("Number of channels", default=10, min=1, max=50)
    with Progress(SpinnerColumn(), TextColumn("[green]Nuking..."), console=console) as progress:
        task = progress.add_task("", total=channel_count)
        for i in range(1, channel_count + 1):
            channel_name = f"{base_name} {i}"
            data = {"name": channel_name}
            try:
                resp = requests.post(f"{DISCORD_API}/guilds/{server_id}/channels", headers=headers, json=data, timeout=10)
                if resp.status_code == 201:
                    channel_id = resp.json()["id"]
                    requests.post(f"{DISCORD_API}/channels/{channel_id}/messages", headers=headers, json={"content": message}, timeout=10)
                progress.update(task, advance=1)
                time.sleep(random.uniform(0.5, 1.0))  # Random interval 0.5-1 second
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error for {channel_name}: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Created {channel_count} channels", title="Server Nuker", border_style="bright_green"))

def webhook_nuker():
    """Spam webhooks with a prompted message."""
    url = Prompt.ask("Enter webhook URL")
    message = Prompt.ask("Enter message to spam")
    count = IntPrompt.ask("Number of messages to spam", default=10, min=1, max=50)
    headers = {"Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Spamming..."), console=console) as progress:
        task = progress.add_task("", total=count)
        for _ in range(count):
            try:
                requests.post(url, headers=headers, json={"content": message}, timeout=10)
                progress.update(task, advance=1)
                time.sleep(0.1)  # Brief delay
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Spammed {count} messages", title="Webhook Nuker", border_style="bright_green"))

def webhook_deleter():
    """Delete a webhook."""
    url = Prompt.ask("Enter webhook URL")
    with Progress(SpinnerColumn(), TextColumn("[green]Deleting..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.delete(url, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 204:
                console.print(Panel("Webhook deleted", title="Webhook Deleter", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def mass_dm():
    """Send mass DMs via Discord API."""
    token = Prompt.ask("Enter Bot Token")
    user_ids = Prompt.ask("Enter user IDs (comma-separated)").split(",")
    message = Prompt.ask("Enter message")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Sending..."), console=console) as progress:
        task = progress.add_task("", total=len(user_ids))
        for user_id in user_ids:
            data = {"content": message}
            try:
                requests.post(f"{DISCORD_API}/users/@me/channels", headers=headers, json={"recipient_id": user_id.strip()}, timeout=10)
                channel_id = requests.get(f"{DISCORD_API}/users/@me/channels", headers=headers, timeout=10).json()[0]["id"]
                requests.post(f"{DISCORD_API}/channels/{channel_id}/messages", headers=headers, json=data, timeout=10)
                progress.update(task, advance=1)
                time.sleep(1)  # Rate limit avoidance
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error for {user_id}: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Sent to {len(user_ids)} users", title="Mass DM", border_style="bright_green"))

def cc_gen():
    """Generate Luhn-valid CC (not real)."""
    def luhn_checksum(card_number):
        digits = [int(x) for x in card_number[:-1]]
        check = 0
        for i, digit in enumerate(digits[::-1]):
            if i % 2 == 0:
                digit *= 2
                if digit > 9:
                    digit -= 9
            check += digit
        return (10 - (check % 10)) % 10
    number = "411111111111" + str(random.randint(1000, 9999))
    check_digit = luhn_checksum(number)
    final_number = number + str(check_digit)
    console.print(Panel(f"CC: {final_number} (Luhn valid, not real)", title="CC Generator", border_style="bright_green"))

def gift_card_gen():
    """Generate gift card code."""
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    pyperclip.copy(code)
    console.print(Panel(f"Gift Card: {code} (Copied to clipboard)", title="Gift Card Generator", border_style="bright_green"))

def ddos_simulator():
    """Send multiple HTTP requests."""
    console.print(Panel("[yellow]Use only on your server. Misuse is illegal.[/yellow]", title="Warning", border_style="yellow"))
    url = Prompt.ask("Enter URL")
    count = IntPrompt.ask("Number of requests (1-10)", default=5, min=1, max=10)
    with Progress(SpinnerColumn(), TextColumn("[green]Sending..."), console=console) as progress:
        task = progress.add_task("", total=count)
        for _ in range(count):
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    progress.update(task, advance=1)
                else:
                    console.print(Panel(f"Error: Status {response.status_code}", title="Error", border_style="red"))
                    progress.update(task, advance=1)
                time.sleep(0.1)
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Sent {count} requests", title="DDOS Simulator", border_style="bright_green"))

def token_gen():
    """Generate random token."""
    token = ''.join(random.choices(string.ascii_letters + string.digits, k=59))
    pyperclip.copy(token)
    console.print(Panel(f"Token: {token} (Copied to clipboard)", title="Token Generator", border_style="bright_green"))

def pin_cracker():
    """Brute force PIN."""
    pin = Prompt.ask("Enter 4-digit PIN to crack")
    if not (pin.isdigit() and len(pin) == 4):
        console.print(Panel("Invalid PIN", title="Error", border_style="red"))
        return
    with Progress(SpinnerColumn(), TextColumn("[green]Cracking..."), console=console) as progress:
        task = progress.add_task("", total=10000)
        for i in range(10000):
            if str(i).zfill(4) == pin:
                progress.update(task, completed=10000)
                console.print(Panel(f"Cracked: {pin}", title="PIN Cracker", border_style="bright_green"))
                return
            progress.update(task, advance=1)
            time.sleep(0.001)
    console.print(Panel("PIN not found", title="Error", border_style="red"))

def account_gen():
    """Generate random username."""
    username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    pyperclip.copy(username)
    console.print(Panel(f"Account: {username} (Copied to clipboard)", title="Account Generator", border_style="bright_green"))

def guild_lookup():
    """Lookup guild info."""
    server_id = Prompt.ask("Enter Guild ID")
    token = Prompt.ask("Enter Bot Token")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Fetching..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.get(f"{DISCORD_API}/guilds/{server_id}", headers=headers, timeout=10).json()
            progress.update(task, completed=1)
            console.print(Panel(f"Guild: {resp['name']} (ID: {resp['id']})", title="Guild Lookup", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def fake_beam_hit():
    """Generate 100 realistic email/password combinations."""
    domains = ["gmail.com", "outlook.com", "hotmail.com"]
    birth_years = list(range(1990, 2011))  # 1990-2010
    emails = []
    passwords = []
    for _ in range(100):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        year = random.choice(birth_years)
        domain = random.choice(domains)
        email = f"{first.lower()}.{last.lower()}{year}@{domain}"
        password = f"{first}{last}{year}123!"
        emails.append(email)
        passwords.append(password)
    table = Table(title="Generated Accounts", style="green", border_style="bright_green")
    table.add_column("Email", style="cyan")
    table.add_column("Password", style="magenta")
    for email, pw in zip(emails, passwords):
        table.add_row(email, pw)
    console.print(Panel(table, border_style="bright_green"))
    pyperclip.copy("\n".join([f"{e}:{p}" for e, p in zip(emails, passwords)]))
    console.print(Panel("100 accounts copied to clipboard", title="Info", border_style="bright_green"))

def proxy_checker():
    """Check proxy validity."""
    proxy = Prompt.ask("Enter proxy (e.g., http://proxy:port)")
    try:
        resp = requests.get("https://api.ipify.org", proxies={"http": proxy, "https": proxy}, timeout=5)
        console.print(Panel(f"Proxy {proxy} is valid", title="Proxy Checker", border_style="bright_green"))
    except Exception as e:
        console.print(Panel(f"Proxy {proxy} is invalid: {e}", title="Error", border_style="red"))

def phone_number_gen():
    """Generate random phone number."""
    number = f"+1-{random.randint(100,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}"
    pyperclip.copy(number)
    console.print(Panel(f"Phone: {number} (Copied to clipboard)", title="Phone Number Generator", border_style="bright_green"))

def phone_number_checker():
    """Check phone number using Numverify API."""
    number = Prompt.ask("Enter phone number (with country code, e.g., +1xxxxxxxxxx)")
    with Progress(SpinnerColumn(), TextColumn("[green]Validating..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            params = {"number": number, "country_code": "", "format": 1}  # Free tier
            resp = requests.get(NUMVERIFY_API, params=params, timeout=10).json()
            progress.update(task, completed=1)
            if resp['valid']:
                result = f"Valid: {resp['local_format']} | Country: {resp['country_name']} | Carrier: {resp['carrier']}"
                console.print(Panel(result, title="Phone Valid", border_style="bright_green"))
            else:
                console.print(Panel(f"Invalid: {resp['number']}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e} (Free tier limit? Sign up at numverify.com)", title="Error", border_style="red"))

def vanity_checker():
    """Check vanity URL."""
    vanity = Prompt.ask("Enter vanity URL")
    token = Prompt.ask("Enter Bot Token")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Checking..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.get(f"{DISCORD_API}/invites/{vanity}", headers=headers, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 200:
                console.print(Panel(f"{vanity} is taken", title="Vanity Checker", border_style="red"))
            else:
                console.print(Panel(f"{vanity} is available", title="Vanity Checker", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def boost_server():
    """Boost server."""
    server_id = Prompt.ask("Enter Server ID")
    token = Prompt.ask("Enter Bot Token")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Boosting..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.post(f"{DISCORD_API}/guilds/{server_id}/premium/subscriptions", headers=headers, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 201:
                console.print(Panel(f"Boosted {server_id}", title="Boost Server", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def anti_vm_lib():
    """Detect VM."""
    import platform
    if platform.machine() == "x86_64" and "QEMU" in os.uname().release:
        console.print(Panel("VM detected", title="Anti-VM Library", border_style="red"))
    else:
        console.print(Panel("No VM detected", title="Anti-VM Library", border_style="bright_green"))

def mass_leave():
    """Leave guilds."""
    token = Prompt.ask("Enter Bot Token")
    guild_ids = Prompt.ask("Enter Guild IDs (comma-separated)").split(",")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Leaving..."), console=console) as progress:
        task = progress.add_task("", total=len(guild_ids))
        for guild_id in guild_ids:
            try:
                requests.delete(f"{DISCORD_API}/users/@me/guilds/{guild_id.strip()}", headers=headers, timeout=10)
                progress.update(task, advance=1)
                time.sleep(1)  # Rate limit
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error for {guild_id}: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Left {len(guild_ids)} guilds", title="Mass Leave", border_style="bright_green"))

def working_tokens():
    """Generate tokens."""
    count = IntPrompt.ask("Number of tokens", default=5)
    tokens = [''.join(random.choices(string.ascii_letters + string.digits, k=59)) for _ in range(count)]
    table = Table(title="Working Tokens", style="green", border_style="bright_green")
    table.add_column("Token", style="magenta")
    for token in tokens:
        table.add_row(token)
    console.print(Panel(table, border_style="bright_green"))
    pyperclip.copy("\n".join(tokens))
    console.print(Panel("Tokens copied to clipboard", title="Info", border_style="bright_green"))

def block_friends():
    """Block friends."""
    token = Prompt.ask("Enter Bot Token")
    user_ids = Prompt.ask("Enter User IDs (comma-separated)").split(",")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Blocking..."), console=console) as progress:
        task = progress.add_task("", total=len(user_ids))
        for user_id in user_ids:
            try:
                requests.put(f"{DISCORD_API}/users/@me/relationships/{user_id.strip()}", headers=headers, json={"type": 2}, timeout=10)
                progress.update(task, advance=1)
                time.sleep(1)  # Rate limit
            except Exception as e:
                progress.update(task, advance=1)
                console.print(Panel(f"Error for {user_id}: {e}", title="Error", border_style="red"))
    console.print(Panel(f"Blocked {len(user_ids)} users", title="Block Friends", border_style="bright_green"))

def server_maker():
    """Create server."""
    token = Prompt.ask("Enter Bot Token")
    name = Prompt.ask("Enter server name")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    data = {"name": name}
    with Progress(SpinnerColumn(), TextColumn("[green]Creating..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.post(f"{DISCORD_API}/guilds", headers=headers, json=data, timeout=10).json()
            progress.update(task, completed=1)
            console.print(Panel(f"Created {name} (ID: {resp['id']})", title="Server Maker", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def pfp_changer():
    """Change PFP."""
    token = Prompt.ask("Enter Bot Token")
    image_path = Prompt.ask("Enter image path (PNG/JPG)")
    with open(image_path, "rb") as image:
        data = {"avatar": base64.b64encode(image.read()).decode()}
        headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Changing..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.patch(f"{DISCORD_API}/users/@me", headers=headers, json=data, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 200:
                console.print(Panel("PFP changed", title="PFP Changer", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def edit_profile():
    """Edit profile."""
    token = Prompt.ask("Enter Bot Token")
    bio = Prompt.ask("Enter new bio")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    data = {"bio": bio}
    with Progress(SpinnerColumn(), TextColumn("[green]Updating..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.patch(f"{DISCORD_API}/users/@me/profile", headers=headers, json=data, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 200:
                console.print(Panel(f"Updated bio: {bio}", title="Edit Profile", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def predictor():
    """Predict weather/market."""
    choice = Prompt.ask("Predict [w]eather or [m]arket?", choices=["w", "m"], default="w")
    if choice == "w":
        resp = requests.get("https://api.openweathermap.org/data/2.5/weather?q=NewYork&appid=YOUR_API_KEY", timeout=10).json()
        console.print(Panel(f"Weather: {resp['weather'][0]['description']}", title="Weather Predictor", border_style="bright_green"))
    else:
        resp = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", timeout=10).json()
        console.print(Panel(f"Market: BTC ${resp['bitcoin']['usd']}", title="Market Predictor", border_style="bright_green"))

def fraud_bibles():
    """Fraud prevention."""
    tips = ["Use strong passwords", "Enable 2FA", "Avoid phishing links"]
    console.print(Panel("\n".join(tips), title="Fraud Prevention", border_style="bright_green"))

def boost_rewards():
    """Boost rewards."""
    server_id = Prompt.ask("Enter Server ID")
    token = Prompt.ask("Enter Bot Token")
    headers = {"Authorization": f"Bot {token}", "Content-Type": "application/json"}
    with Progress(SpinnerColumn(), TextColumn("[green]Boosting..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.post(f"{DISCORD_API}/guilds/{server_id}/premium/subscriptions", headers=headers, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 201:
                console.print(Panel(f"Boosted rewards for {server_id}", title="Boost Rewards", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def web_generators():
    """Generate HTML."""
    content = Prompt.ask("Enter content")
    html = f"<html><body><h1>{content}</h1></body></html>"
    with open("output.html", "w") as f:
        f.write(html)
    console.print(Panel("Generated output.html", title="Web Generator", border_style="bright_green"))

def steam_accs():
    """Generate Steam accounts."""
    username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    pyperclip.copy(f"{username}:{password}")
    console.print(Panel(f"Steam: {username} (Pass: {password}, Copied)", title="Steam Accounts", border_style="bright_green"))

def km_methods():
    """Key/mouse simulation."""
    from pynput.keyboard import Key, Controller
    keyboard = Controller()
    with Progress(SpinnerColumn(), TextColumn("[green]Pressing..."), console=console) as progress:
        task = progress.add_task("", total=5)
        for _ in range(5):
            keyboard.press(Key.space)
            keyboard.release(Key.space)
            progress.update(task, advance=1)
            time.sleep(0.2)
    console.print(Panel("Pressed space 5 times", title="1K Methods", border_style="bright_green"))

def yt_view_bot():
    """Redirect to zefoy."""
    webbrowser.open("https://zefoy.com")
    console.print(Panel("Redirected to zefoy.com for views", title="YT View Bot", border_style="bright_green"))

def roblox_methods():
    """Display Roblox hacking methods info."""
    info = """
Common Roblox Account Hacking Methods (Educational - Do Not Use):

1. Malicious Chrome Extensions (e.g., SearchBlox): Installed 200k+ times, steals credentials via backdoors. Fix: Remove extensions, change passwords.

2. Fake Websites/Phishing: Links like 'riblox.eu' instead of 'roblox.com' capture login/2FA. Example: Discord links promising free Robux.

3. Chrome Extensions like 'Roblox Trade Bot': Send cookies to Discord webhooks, stealing Robux.

Prevention:
- Never install unofficial extensions.
- Verify URLs (roblox.com only).
- Enable 2FA, use strong passwords.
- Clear cookies if compromised.

Sources: Bitdefender, BleepingComputer, Roblox Support.
"""
    console.print(Panel(info, title="Roblox Methods (Educational)", border_style="yellow"))

def tiktok_like_bot():
    """Redirect to zefoy."""
    webbrowser.open("https://zefoy.com")
    console.print(Panel("Redirected to zefoy.com for likes", title="TikTok Like Bot", border_style="bright_green"))

def tiktok_follow_bot():
    """Redirect to zefoy."""
    webbrowser.open("https://zefoy.com")
    console.print(Panel("Redirected to zefoy.com for follows", title="TikTok Follow Bot", border_style="bright_green"))

def steam_gen():
    """Generate Steam key."""
    key = ''.join(random.choices(string.ascii_uppercase + string.digits, k=15))
    pyperclip.copy(key)
    console.print(Panel(f"Steam Key: {key} (Copied)", title="Steam Generator", border_style="bright_green"))

def dualhook_rbxflip():
    """Roblox flip."""
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get("https://www.roblox.com/games")
    time.sleep(2)
    driver.quit()
    console.print(Panel("Opened Roblox games (flip placeholder)", title="Dualhook Rbxflip", border_style="bright_green"))

def quadhook_logger():
    """Log webhook."""
    url = Prompt.ask("Enter webhook URL")
    data = {"content": f"Log at {datetime.now()}"}
    with Progress(SpinnerColumn(), TextColumn("[green]Logging..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.post(url, json=data, timeout=10)
            progress.update(task, completed=1)
            if resp.status_code == 204:
                console.print(Panel(f"Logged {url}", title="Quadhook Logger", border_style="bright_green"))
            else:
                console.print(Panel(f"Error: {resp.status_code}", title="Error", border_style="red"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def text_encryption():
    """Encrypt text."""
    action = Prompt.ask("Choose [e]ncrypt or [d]ecrypt", choices=["e", "d"], default="e")
    text = Prompt.ask("Enter text")
    shift = IntPrompt.ask("Shift value", default=3)
    if action == "e":
        result = ''.join(chr((ord(c) + shift - 65) % 26 + 65) if c.isupper() else chr((ord(c) + shift - 97) % 26 + 97) if c.islower() else c for c in text)
    else:
        result = ''.join(chr((ord(c) - shift - 65) % 26 + 65) if c.isupper() else chr((ord(c) - shift - 97) % 26 + 97) if c.islower() else c for c in text)
    console.print(Panel(f"Result: {result}", title="Text Encryption", border_style="bright_green"))

def file_hash_generator():
    """Hash file."""
    file_path = Prompt.ask("Enter file path")
    hash_type = Prompt.ask("Choose [m]d5 or [s]ha256", choices=["m", "s"], default="m")
    with Progress(SpinnerColumn(), TextColumn("[green]Computing..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            hasher = hashlib.md5() if hash_type == "m" else hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            progress.update(task, completed=1)
            console.print(Panel(f"Hash: {hasher.hexdigest()}", title="File Hash Generator", border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def port_scanner():
    """Scan ports."""
    host = Prompt.ask("Enter host", default="localhost")
    ports = Prompt.ask("Enter ports (e.g., 80,443 or 1-100)", default="80,443")
    open_ports = []
    if '-' in ports:
        start, end = map(int, ports.split('-'))
        port_range = range(start, end + 1)
    else:
        port_range = [int(p) for p in ports.split(',')]
    with Progress(SpinnerColumn(), TextColumn("[green]Scanning..."), console=console) as progress:
        task = progress.add_task("", total=len(port_range))
        for port in port_range:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            if sock.connect_ex((host, port)) == 0:
                open_ports.append(port)
            sock.close()
            progress.update(task, advance=1)
    table = Table(title="Port Scan", style="green", border_style="bright_green")
    table.add_column("Port", style="cyan")
    table.add_column("Status", style="magenta")
    for port in port_range:
        table.add_row(str(port), "Open" if port in open_ports else "Closed")
    console.print(Panel(table, border_style="bright_green"))

def base64_coder():
    """Base64 encode/decode."""
    action = Prompt.ask("Choose [e]ncode or [d]ecode", choices=["e", "d"], default="e")
    text = Prompt.ask("Enter text")
    try:
        result = base64.b64encode(text.encode()).decode() if action == "e" else base64.b64decode(text.encode()).decode()
        console.print(Panel(f"Result: {result}", title="Base64 Coder", border_style="bright_green"))
    except Exception as e:
        console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def http_header_analyzer():
    """Analyze HTTP headers."""
    url = Prompt.ask("Enter URL")
    with Progress(SpinnerColumn(), TextColumn("[green]Analyzing..."), console=console) as progress:
        task = progress.add_task("", total=1)
        try:
            resp = requests.head(url, timeout=10, allow_redirects=True)
            progress.update(task, completed=1)
            table = Table(title="HTTP Headers", style="green", border_style="bright_green")
            table.add_column("Header", style="cyan")
            table.add_column("Value", style="magenta")
            for k, v in resp.headers.items():
                table.add_row(k, v)
            console.print(Panel(table, border_style="bright_green"))
        except Exception as e:
            progress.update(task, completed=1)
            console.print(Panel(f"Error: {e}", title="Error", border_style="red"))

def mac_address_generator():
    """Generate random MAC address."""
    mac = [random.randint(0x00, 0xff) for _ in range(6)]
    mac_str = ':'.join(f"{x:02x}" for x in mac)
    pyperclip.copy(mac_str)
    console.print(Panel(f"MAC: {mac_str} (Copied)", title="MAC Address Generator", border_style="bright_green"))

def display_menu():
    """Display tower UI."""
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="status", size=2)
    )
    layout["body"].split_row(
        Layout(name="left_panel", ratio=1),
        Layout(name="spine", size=2),
        Layout(name="right_panel", ratio=1)
    )

    layout["header"].update(Panel(Text("EXPLOIT TOOLS", justify="center"), border_style="bright_green"))
    layout["status"].update(Panel(Text(f"Status: Running | Time: {datetime.now().strftime('%I:%M %p EDT, %m/%d/%Y')}", style="dim green", justify="center"), border_style="bright_green"))
    layout["spine"].update(Panel(Text("[green]T O W E R  S P I N E[/green]", justify="center"), border_style="bright_green"))

    options = [
        ("0", "Server Nuker"),
        ("2", "Webhook Nuker"),
        ("3", "Nitro Generator"),
        ("4", "Webhook Deleter"),
        ("5", "Mass DM"),
        ("6", "CC Generator"),
        ("7", "Gift Card Generator"),
        ("8", "DDOS Simulator"),
        ("9", "Token Generator"),
        ("10", "Token Checker"),
        ("11", "IP Lookup"),
        ("12", "Guild Lookup"),
        ("13", "Fake Beam Hit"),
        ("14", "Proxy Checker"),
        ("15", "Phone Number Generator"),
        ("16", "Phone Number Checker"),
        ("17", "Vanity Checker"),
        ("18", "Boost Server"),
        ("19", "Anti-VM Library"),
        ("20", "Mass Leave"),
        ("21", "Working Tokens"),
        ("22", "Block Friends"),
        ("23", "Server Maker"),
        ("24", "PFP Changer"),
        ("25", "Edit Profile"),
        ("26", "Predictor"),
        ("27", "Fraud Bibles"),
        ("28", "Boost Rewards"),
        ("29", "Web Generators"),
        ("30", "Steam Accounts"),
        ("31", "1K Methods"),
        ("32", "YT View Bot"),
        ("33", "YouTube Downloader"),
        ("34", "Roblox Methods"),
        ("35", "TikTok Like Bot"),
        ("36", "TikTok Follow Bot"),
        ("37", "Steam Generator"),
        ("38", "Dualhook Rbxflip"),
        ("39", "Quadhook Logger"),
        ("40", "Password Generator"),
        ("41", "QR Code Generator"),
        ("42", "Text Encryption"),
        ("43", "File Hash Generator"),
        ("44", "Port Scanner"),
        ("45", "Base64 Coder"),
        ("46", "HTTP Header Analyzer"),
        ("47", "MAC Address Generator"),
        ("48", "Currency Converter"),
    ]

    left_table = Table(border_style="bright_green")
    right_table = Table(border_style="bright_green")
    left_table.add_column("ID", style="cyan", width=5)
    left_table.add_column("Option", style="magenta")
    right_table.add_column("ID", style="cyan", width=5)
    right_table.add_column("Option", style="magenta")

    for i, (id_, opt) in enumerate(options):
        if i < len(options) // 2:
            left_table.add_row(id_, opt)
        else:
            right_table.add_row(id_, opt)

    layout["left_panel"].update(Panel(left_table, border_style="bright_green"))
    layout["right_panel"].update(Panel(right_table, border_style="bright_green"))

    console.print(layout)

def main():
    while True:
        clear_screen()
        display_menu()
        choice = Prompt.ask("Enter choice (0-48)", default="q")
        clear_screen()
        if choice == "q":
            console.print(Panel("Shutting down...", title="Exit", border_style="bright_green"))
            break
        elif choice == "0":
            server_nuker()
        elif choice == "2":
            webhook_nuker()
        elif choice == "3":
            generate_nitro()
        elif choice == "4":
            webhook_deleter()
        elif choice == "5":
            mass_dm()
        elif choice == "6":
            cc_gen()
        elif choice == "7":
            gift_card_gen()
        elif choice == "8":
            ddos_simulator()
        elif choice == "9":
            token_gen()
        elif choice == "10":
            check_discord_token()
        elif choice == "11":
            ip_info_lookup()
        elif choice == "12":
            guild_lookup()
        elif choice == "13":
            fake_beam_hit()
        elif choice == "14":
            proxy_checker()
        elif choice == "15":
            phone_number_gen()
        elif choice == "16":
            phone_number_checker()
        elif choice == "17":
            vanity_checker()
        elif choice == "18":
            boost_server()
        elif choice == "19":
            anti_vm_lib()
        elif choice == "20":
            mass_leave()
        elif choice == "21":
            working_tokens()
        elif choice == "22":
            block_friends()
        elif choice == "23":
            server_maker()
        elif choice == "24":
            pfp_changer()
        elif choice == "25":
            edit_profile()
        elif choice == "26":
            predictor()
        elif choice == "27":
            fraud_bibles()
        elif choice == "28":
            boost_rewards()
        elif choice == "29":
            web_generators()
        elif choice == "30":
            steam_accs()
        elif choice == "31":
            km_methods()
        elif choice == "32":
            yt_view_bot()
        elif choice == "33":
            download_youtube()
        elif choice == "34":
            roblox_methods()
        elif choice == "35":
            tiktok_like_bot()
        elif choice == "36":
            tiktok_follow_bot()
        elif choice == "37":
            steam_gen()
        elif choice == "38":
            dualhook_rbxflip()
        elif choice == "39":
            quadhook_logger()
        elif choice == "40":
            generate_password()
        elif choice == "41":
            generate_qr()
        elif choice == "42":
            text_encryption()
        elif choice == "43":
            file_hash_generator()
        elif choice == "44":
            port_scanner()
        elif choice == "45":
            base64_coder()
        elif choice == "46":
            http_header_analyzer()
        elif choice == "47":
            mac_address_generator()
        elif choice == "48":
            currency_converter()
        else:
            console.print(Panel("Invalid choice", title="Error", border_style="red"))
        if choice != "q":
            Prompt.ask("Press Enter to continue", default="")
            time.sleep(0.1)

if __name__ == "__main__":
    main()