import os
import sys
import time
import json
import urllib.parse
import threading
import asyncio
import webbrowser
from datetime import datetime
import customtkinter as ctk
from PIL import Image

try:
    import requests
    from telethon import TelegramClient, functions
    from telethon.errors import SessionPasswordNeededError
except ImportError as e:
    print(f"Required dependency missing: {e}. Please run: pip install customtkinter telethon requests")
    sys.exit(1)

# --- Configuration ---
API_ID = 28752231
API_HASH = 'ec1c1f2c30e2f1855c3edee7e348480b'

class TelegramAdGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Trewards Ad Watcher")
        self.geometry("450x850")
        self.minsize(400, 700)
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.client = None
        self.phone_number = None
        self.phone_code_hash = None

        # Load logo image (once, reused across screens)
        self.logo_image = None
        self.logo_small = None
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "treward_logo.png")
        # Download logo if missing
        if not os.path.exists(logo_path):
            try:
                import urllib.request
                req = urllib.request.Request(
                    "https://cdn.corenexis.com/files/c/3587789720.jpg",
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                )
                with urllib.request.urlopen(req) as resp, open(logo_path, "wb") as f:
                    f.write(resp.read())
            except Exception:
                pass
        try:
            img = Image.open(logo_path)
            self.logo_image = ctk.CTkImage(light_image=img, dark_image=img, size=(180, 180))
            self.logo_small = ctk.CTkImage(light_image=img, dark_image=img, size=(48, 48))
        except Exception:
            pass

        self.total_ads_run = 0
        self.global_server_balance = 0  # tracks sum of latest server balances

        self.active_clients = []

        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self.start_async_loop, daemon=True)
        self.thread.start()

        self.setup_warning_ui()

    def start_async_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def run_async(self, coro):
        asyncio.run_coroutine_threadsafe(coro, self.loop)

    def clear_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ─────────────────────── WARNING / DISCLAIMER UI ───────────────────────
    def setup_warning_ui(self):
        self.clear_ui()

        # Full-screen background frame
        bg = ctk.CTkFrame(self, fg_color="#1a0000")
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Warning icon + logo
        if self.logo_image:
            ctk.CTkLabel(bg, image=self.logo_image, text="").pack(pady=(30, 4))
        else:
            ctk.CTkLabel(bg, text="⚠️", font=("Arial", 56)).pack(pady=(50, 4))
        ctk.CTkLabel(bg, text="IMPORTANT WARNING", font=("Arial", 22, "bold"), text_color="#ff4444").pack(pady=(0, 16))

        # Warning message box
        msg_frame = ctk.CTkFrame(bg, fg_color="#2a0000", corner_radius=12)
        msg_frame.pack(padx=24, pady=8, fill="x")

        warning_text = (
            "🚫  Using this script may result in your"
            " Telegram account being PERMANENTLY BANNED."
            "\n\n"
            "⚠️  This tool is for educational purposes only."
            " The developer (JACKY SCRIPTS) is NOT responsible"
            " for any account bans, losses, or damages caused"
            " by using this script."
            "\n\n"
            "📌  By clicking RUN SCRIPT you agree that:"
            "\n   • You are using this at your own risk."
            "\n   • Your account may get flagged or banned."
            "\n   • The developer holds no liability."
            "\n\n"
            "🛑  We strongly recommend NOT using this script"
            " on your primary Telegram account."
        )
        ctk.CTkLabel(msg_frame, text=warning_text, font=("Arial", 12),
                     text_color="#ffcccc", justify="left", wraplength=380).pack(padx=16, pady=16)

        # Buttons
        btn_row = ctk.CTkFrame(bg, fg_color="transparent")
        btn_row.pack(padx=24, pady=20, fill="x")

        ctk.CTkButton(
            btn_row, text="🚪  EXIT",
            fg_color="#333", hover_color="#555",
            height=48, font=("Arial", 14, "bold"),
            command=self.destroy
        ).pack(side="left", expand=True, padx=(0, 8))

        ctk.CTkButton(
            btn_row, text="🔴  RUN SCRIPT",
            fg_color="#cc0000", hover_color="#990000",
            height=48, font=("Arial", 14, "bold"),
            command=self.setup_login_ui
        ).pack(side="right", expand=True, padx=(8, 0))

        # Developer credit at bottom
        ctk.CTkLabel(bg, text="Developer: Nishu Sharma",
                     font=("Arial", 11, "italic"), text_color="gold").pack(side="bottom", pady=12)

    # ─────────────────────── LOGIN UI ───────────────────────
    def setup_login_ui(self):
        self.clear_ui()

        self.frame = ctk.CTkFrame(self)
        self.frame.place(relx=0.5, rely=0.5, anchor=ctk.CENTER, relwidth=0.88)

        # Logo + Title
        if self.logo_small:
            logo_row = ctk.CTkFrame(self.frame, fg_color="transparent")
            logo_row.pack(pady=(20, 4))
            ctk.CTkLabel(logo_row, image=self.logo_small, text="").pack(side="left", padx=(0, 8))
            ctk.CTkLabel(logo_row, text="Trewards", font=("Arial", 28, "bold"), text_color="#f0c040").pack(side="left")
        else:
            ctk.CTkLabel(self.frame, text="🤖 Trewards", font=("Arial", 28, "bold")).pack(pady=(20, 4))

        ctk.CTkLabel(self.frame, text="Auto Ad Watcher", font=("Arial", 14), text_color="#aaa").pack(pady=(0, 16))

        self.phone_entry = ctk.CTkEntry(self.frame, placeholder_text="Phone Number (+1234567890)", height=42)
        self.phone_entry.pack(pady=6, padx=20, fill="x")

        self.submit_phone_btn = ctk.CTkButton(self.frame, text="Send Code", height=42, command=self.on_submit_phone)
        self.submit_phone_btn.pack(pady=6, padx=20, fill="x")

        self.code_entry = ctk.CTkEntry(self.frame, placeholder_text="Enter OTP Code", height=42)
        self.submit_code_btn = ctk.CTkButton(self.frame, text="Verify Code", height=42, command=self.on_submit_code)

        self.status_label = ctk.CTkLabel(self.frame, text="", text_color="yellow", wraplength=340)
        self.status_label.pack(pady=10, padx=20)

    def on_submit_phone(self):
        self.phone_number = self.phone_entry.get().strip()
        if not self.phone_number:
            self.status_label.configure(text="Please enter a phone number")
            return
        self.submit_phone_btn.configure(state="disabled")
        self.status_label.configure(text="Requesting OTP code...")
        self.run_async(self.request_code("treward_main"))

    async def request_code(self, session_name):
        try:
            self.client = TelegramClient(session_name, API_ID, API_HASH)
            await self.client.connect()
            if not await self.client.is_user_authorized():
                res = await self.client.send_code_request(self.phone_number)
                self.phone_code_hash = res.phone_code_hash
                self.after(0, self.show_code_input)
            else:
                self.after(0, lambda: self.status_label.configure(text="Already authorized!"))
                self.after(1000, self.start_dashboard_transition)
        except Exception as e:
            self.after(0, lambda err=e: self.status_label.configure(text=f"Error: {err}"))
            self.after(0, lambda: self.submit_phone_btn.configure(state="normal"))

    def show_code_input(self):
        self.status_label.configure(text="✅ Code sent to your Telegram!")
        self.phone_entry.configure(state="disabled")
        self.submit_phone_btn.pack_forget()
        self.code_entry.pack(pady=6, padx=20, fill="x")
        self.submit_code_btn.pack(pady=6, padx=20, fill="x")

    def on_submit_code(self):
        code = self.code_entry.get().strip()
        if not code:
            self.status_label.configure(text="Please enter the OTP code")
            return
        self.submit_code_btn.configure(state="disabled")
        self.status_label.configure(text="Verifying code...")
        self.run_async(self.verify_code(code))

    async def verify_code(self, code):
        try:
            await self.client.sign_in(self.phone_number, code, phone_code_hash=self.phone_code_hash)
            self.after(0, lambda: self.status_label.configure(text="✅ Login Successful!"))
            self.after(1000, self.start_dashboard_transition)
        except SessionPasswordNeededError:
            self.after(0, lambda: self.status_label.configure(text="⚠️ 2FA Password Required (Not Supported Yet)"))
        except Exception as e:
            self.after(0, lambda err=e: self.status_label.configure(text=f"Error: {err}"))
            self.after(0, lambda: self.submit_code_btn.configure(state="normal"))

    def start_dashboard_transition(self):
        self.status_label.configure(text="Fetching account info...")
        self.run_async(self.prepare_dashboard())

    async def prepare_dashboard(self):
        try:
            me = await self.client.get_me()
            username = me.first_name or me.username or "Main_User"
            bot = await self.client.get_entity("treward_ton_bot")
            web_view = await self.client(functions.messages.RequestWebViewRequest(
                peer=bot, bot=bot, platform='android', from_bot_menu=True,
                url='https://trewards-frontend.onrender.com'
            ))
            init_data = urllib.parse.unquote(web_view.url.split('tgWebAppData=')[1].split('&tgWebAppVersion')[0])
            acc_info = {
                'client': self.client,
                'init_data': init_data,
                'name': username,
                'is_active': True,
                'server_balance': 0,
                'bal_label': None,
                'btn': None
            }
            self.active_clients.append(acc_info)
            self.after(0, self.setup_dashboard_ui)
        except Exception as e:
            self.after(0, lambda err=e: self.status_label.configure(text=f"Error: {err}"))

    # ─────────────────────── DASHBOARD UI (Vertical / Mobile-First) ───────────────────────
    def setup_dashboard_ui(self):
        self.clear_ui()
        self.title("Trewards — Multi-Account Dashboard")

        # ── Header Bar ──
        header = ctk.CTkFrame(self, height=60, corner_radius=0)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="Developer: Nishu Sharma", font=("Arial", 12, "italic"), text_color="gold").pack(side="left", padx=12, pady=10)

        self.global_bal_label = ctk.CTkLabel(header, text="💰 Total: 0", font=("Arial", 14, "bold"), text_color="#2ecc71")
        self.global_bal_label.pack(side="right", padx=12, pady=10)

        # ── Account Management Section ──
        acc_section = ctk.CTkFrame(self)
        acc_section.pack(fill="x", padx=12, pady=(10, 4))

        top_row = ctk.CTkFrame(acc_section, fg_color="transparent")
        top_row.pack(fill="x", pady=4, padx=8)

        ctk.CTkLabel(top_row, text="Account Management", font=("Arial", 15, "bold")).pack(side="left")
        self.acc_count_label = ctk.CTkLabel(top_row, text=f"Connected: {len(self.active_clients)}", text_color="#3498db")
        self.acc_count_label.pack(side="right")

        # Scrollable Accounts List — fixed height so it doesn't expand and push logs off-screen
        self.acc_scroll = ctk.CTkScrollableFrame(acc_section, height=160)
        self.acc_scroll.pack(fill="x", padx=5, pady=5)

        self.btn_multi = ctk.CTkButton(acc_section, text="➕ Add Multiple Accounts", fg_color="#9b59b6", hover_color="#8e44ad", height=36, command=self.open_multi_account_window)
        self.btn_multi.pack(fill="x", padx=8, pady=(4, 4))

        # ── Social Buttons (below Add Multiple Accounts) ──
        social_row = ctk.CTkFrame(acc_section, fg_color="transparent")
        social_row.pack(fill="x", padx=8, pady=(0, 8))

        ctk.CTkButton(
            social_row, text="📢 Join Telegram",
            fg_color="#0088cc", hover_color="#006699",
            height=34, font=("Arial", 12),
            command=lambda: webbrowser.open("https://t.me/javagoat")
        ).pack(side="left", expand=True, padx=(0, 4))

        ctk.CTkButton(
            social_row, text="▶ YouTube",
            fg_color="#cc0000", hover_color="#990000",
            height=34, font=("Arial", 12),
            command=lambda: webbrowser.open("https://youtube.com/@javagoat9?si=3bvKvcd64fs_LKul")
        ).pack(side="right", expand=True, padx=(4, 0))

        # ── Live Logs Section ──
        log_section = ctk.CTkFrame(self)
        log_section.pack(fill="both", expand=True, padx=12, pady=4)

        ctk.CTkLabel(log_section, text="🔥 Live Logs", font=("Arial", 14, "bold")).pack(pady=(8, 4))

        self.log_textbox = ctk.CTkTextbox(log_section, state="disabled", font=("Consolas", 11))
        self.log_textbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # ── Stats Bar ──
        stats_bar = ctk.CTkFrame(self, height=48, corner_radius=0)
        stats_bar.pack(fill="x")
        stats_bar.pack_propagate(False)

        self.total_ads_label = ctk.CTkLabel(stats_bar, text="Ads Run: 0", font=("Arial", 12))
        self.total_ads_label.pack(side="left", padx=14)

        self.time_label = ctk.CTkLabel(stats_bar, text="--:--:--", font=("Arial", 12))
        self.time_label.pack(side="right", padx=14)



        self.update_time()

        for acc in self.active_clients:
            self.add_account_row_ui(acc)
            self.run_async(self.ad_watcher_loop(acc))

    # ─────────────────────── ACCOUNT ROW ───────────────────────
    def add_account_row_ui(self, acc_info):
        row = ctk.CTkFrame(self.acc_scroll, corner_radius=8, fg_color=("#2b2b2b", "#2b2b2b"))
        row.pack(fill="x", pady=4, padx=4)

        info_frame = ctk.CTkFrame(row, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=8, pady=6)

        ctk.CTkLabel(info_frame, text=acc_info['name'], font=("Arial", 13, "bold")).pack(anchor="w")

        bal_label = ctk.CTkLabel(info_frame, text="Balance: fetching...", font=("Arial", 11), text_color="#2ecc71")
        bal_label.pack(anchor="w")

        btn = ctk.CTkButton(row, text="Disconnect", fg_color="#e74c3c", hover_color="#c0392b",
                            width=95, height=30, font=("Arial", 11))
        btn.configure(command=lambda a=acc_info: self.toggle_account_state(a))
        btn.pack(side="right", padx=8, pady=8)

        acc_info['bal_label'] = bal_label
        acc_info['btn'] = btn

    def toggle_account_state(self, acc_info):
        acc_info['is_active'] = not acc_info['is_active']
        if acc_info['is_active']:
            acc_info['btn'].configure(text="Disconnect", fg_color="#e74c3c", hover_color="#c0392b")
            self.log_message(f"[{acc_info['name']}] ▶ Resumed mining.")
        else:
            acc_info['btn'].configure(text="Connect", fg_color="#2ecc71", hover_color="#27ae60", text_color="black")
            self.log_message(f"[{acc_info['name']}] ⏸ Paused mining.")

    # ─────────────────────── HELPERS ───────────────────────
    def update_time(self):
        self.time_label.configure(text=datetime.now().strftime('%H:%M:%S'))
        self.after(1000, self.update_time)

    def log_message(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def update_stats(self, acc_info, log_text, new_balance, coins_earned):
        self.log_message(log_text)

        # Update individual account's server balance
        if new_balance != "N/A":
            try:
                acc_info['server_balance'] = float(new_balance)
                acc_info['bal_label'].configure(text=f"Balance: {new_balance}  (+{coins_earned})")
            except:
                acc_info['bal_label'].configure(text=f"Mined: +{coins_earned}")
        else:
            acc_info['bal_label'].configure(text=f"Mined: +{coins_earned}")

        # Recompute global balance as sum of all server balances
        self.global_server_balance = sum(a['server_balance'] for a in self.active_clients)
        self.global_bal_label.configure(text=f"💰 Total: {int(self.global_server_balance)}")

        self.total_ads_run += 1
        self.total_ads_label.configure(text=f"Ads Run: {self.total_ads_run}")

    # ─────────────────────── AD WATCHER LOOP ───────────────────────
    async def ad_watcher_loop(self, acc_info):
        init_data = acc_info['init_data']
        name = acc_info['name']
        url = "https://trewards.duckdns.org/api/watch-ad"
        ads = ["ad_b1", "ad_b2"]
        headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

        self.after(0, lambda: self.log_message(f"[{name}] 🚀 Mining started | 5s interval"))

        while True:
            for ad in ads:
                if not acc_info['is_active']:
                    await asyncio.sleep(5)
                    break

                try:
                    payload = {"init_data": init_data, "ad_id": ad}
                    response = await self.loop.run_in_executor(
                        None, lambda p=payload: requests.post(url, data=json.dumps(p), headers=headers)
                    )
                    result = response.json()

                    if result.get("success"):
                        new_bal = result.get('new_balance', 'N/A')
                        earned = result.get('coins_earned', 0)
                        log_text = f"[{name}] ✔ {ad} | Mined: +{earned} | Bal: {new_bal}"
                        self.after(0, lambda a=acc_info, lt=log_text, nb=new_bal, e=earned: self.update_stats(a, lt, nb, e))
                    else:
                        msg = result.get('message', 'Unknown error')
                        log_text = f"[{name}] ✖ {ad} FAILED | {msg}"
                        self.after(0, lambda lt=log_text: self.log_message(lt))

                except Exception as e:
                    self.after(0, lambda err=e, n=name: self.log_message(f"[{n}] ⚠ Error: {err}"))

                await asyncio.sleep(5)

    # ─────────────────────── MULTI-ACCOUNT FLOW ───────────────────────
    def open_multi_account_window(self):
        dialog = ctk.CTkInputDialog(text="How many additional accounts to add?", title="Add Accounts")
        result = dialog.get_input()
        try:
            num_accounts = int(result)
            if num_accounts > 0:
                self.start_multi_flow(num_accounts)
        except:
            self.log_message("[!] Invalid input — enter a number.")

    def start_multi_flow(self, total_accounts):
        self.multi_window = ctk.CTkToplevel(self)
        self.multi_window.title("Multi-Account Setup")
        self.multi_window.geometry("420x420")
        self.multi_window.transient(self)
        self.multi_total = total_accounts
        self.multi_current = 1
        self.m_client = None
        self.m_phone = None
        self.m_hash = None
        self.setup_multi_ui()

    def setup_multi_ui(self):
        for w in self.multi_window.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.multi_window, text=f"Account {self.multi_current} / {self.multi_total}",
                     font=("Arial", 20, "bold")).pack(pady=20)

        self.m_status = ctk.CTkLabel(self.multi_window, text="", text_color="yellow", wraplength=370)
        self.m_status.pack(pady=4)

        self.m_phone_entry = ctk.CTkEntry(self.multi_window, placeholder_text="Phone Number", height=40)
        self.m_phone_entry.pack(pady=8, padx=20, fill="x")

        self.m_send_btn = ctk.CTkButton(self.multi_window, text="Send Code", height=40, command=self.m_send_code)
        self.m_send_btn.pack(pady=6, padx=20, fill="x")

        self.m_code_entry = ctk.CTkEntry(self.multi_window, placeholder_text="Enter OTP Code", height=40)
        self.m_verify_btn = ctk.CTkButton(self.multi_window, text="Verify Code", height=40, command=self.m_verify_code)

        ctk.CTkButton(self.multi_window, text="Skip Account", fg_color="gray", hover_color="#555",
                      height=36, command=self.m_next_account).pack(pady=6, padx=20, fill="x")

    def m_send_code(self):
        self.m_phone = self.m_phone_entry.get().strip()
        if not self.m_phone:
            return
        self.m_send_btn.configure(state="disabled")
        self.m_status.configure(text="Requesting code...")
        self.run_async(self.m_request_code_async())

    async def m_request_code_async(self):
        session_name = f"treward_multi_{int(time.time())}_{self.multi_current}"
        try:
            self.m_client = TelegramClient(session_name, API_ID, API_HASH)
            await self.m_client.connect()
            if not await self.m_client.is_user_authorized():
                res = await self.m_client.send_code_request(self.m_phone)
                self.m_hash = res.phone_code_hash
                self.after(0, self.m_show_code_input)
            else:
                self.after(0, lambda: self.m_status.configure(text="Already logged in!"))
                self.run_async(self.m_finalize_account())
        except Exception as e:
            self.after(0, lambda err=e: self.m_status.configure(text=f"Error: {err}"))
            self.after(0, lambda: self.m_send_btn.configure(state="normal"))

    def m_show_code_input(self):
        self.m_status.configure(text="✅ Code sent!")
        self.m_phone_entry.configure(state="disabled")
        self.m_send_btn.pack_forget()
        self.m_code_entry.pack(pady=8, padx=20, fill="x")
        self.m_verify_btn.pack(pady=6, padx=20, fill="x")

    def m_verify_code(self):
        code = self.m_code_entry.get().strip()
        if not code:
            return
        self.m_verify_btn.configure(state="disabled")
        self.m_status.configure(text="Verifying...")
        self.run_async(self.m_verify_code_async(code))

    async def m_verify_code_async(self, code):
        try:
            await self.m_client.sign_in(self.m_phone, code, phone_code_hash=self.m_hash)
            self.after(0, lambda: self.m_status.configure(text="✅ Success! Fetching info..."))
            await self.m_finalize_account()
        except Exception as e:
            self.after(0, lambda err=e: self.m_status.configure(text=f"Error: {err}"))
            self.after(0, lambda: self.m_verify_btn.configure(state="normal"))

    async def m_finalize_account(self):
        try:
            me = await self.m_client.get_me()
            username = me.first_name or me.username or f"Account_{self.multi_current}"
            bot = await self.m_client.get_entity("treward_ton_bot")
            web_view = await self.m_client(functions.messages.RequestWebViewRequest(
                peer=bot, bot=bot, platform='android', from_bot_menu=True,
                url='https://trewards-frontend.onrender.com'
            ))
            init_data = urllib.parse.unquote(web_view.url.split('tgWebAppData=')[1].split('&tgWebAppVersion')[0])
            acc_info = {
                'client': self.m_client,
                'init_data': init_data,
                'name': username,
                'is_active': True,
                'server_balance': 0,
                'bal_label': None,
                'btn': None
            }
            self.active_clients.append(acc_info)
            self.after(0, lambda: self.log_message(f"[*] ✅ Account added: {username}"))
            self.after(0, lambda a=acc_info: self.add_account_row_ui(a))
            self.after(0, lambda: self.acc_count_label.configure(text=f"Connected: {len(self.active_clients)}"))
            self.run_async(self.ad_watcher_loop(acc_info))
            self.after(0, self.m_next_account)
        except Exception as e:
            self.after(0, lambda err=e: self.m_status.configure(text=f"Fetch Error: {err}"))

    def m_next_account(self):
        self.multi_current += 1
        if self.multi_current > self.multi_total:
            self.multi_window.destroy()
            self.log_message("[*] ✅ Multi-account setup complete.")
        else:
            self.setup_multi_ui()


if __name__ == "__main__":
    app = TelegramAdGUI()
    app.mainloop()
