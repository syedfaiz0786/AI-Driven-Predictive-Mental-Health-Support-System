"""
MindCare - Mental Health App Simulator
A colorful, fully working Python tkinter app for classroom demonstration.
Run with: python mental_health_app.py
No extra installs needed (uses only standard library).
"""

import tkinter as tk
from tkinter import messagebox, font
import random
import math
import time
import threading

# ─────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────
BG_DARK     = "#0D0D1A"
BG_CARD     = "#16213E"
BG_CARD2    = "#1A1A2E"
ACCENT_BLUE = "#4CC9F0"
ACCENT_PINK = "#F72585"
ACCENT_PURP = "#7209B7"
ACCENT_TEAL = "#4ECDC4"
ACCENT_YELL = "#FFD166"
ACCENT_ORAN = "#FF6B35"
ACCENT_GREE = "#06D6A0"
TEXT_WHITE  = "#FFFFFF"
TEXT_GREY   = "#A0A0C0"
TEXT_DARK   = "#0D0D1A"

# ─────────────────────────────────────────────
#  IN-MEMORY DATA STORE
# ─────────────────────────────────────────────
users = {}           # email -> user dict
mood_logs = {}       # email -> list of (timestamp, mood, note)
chat_history = {}    # email -> list of (sender, text)
current_user = [None]

MOODS = ["😊 Happy", "😌 Calm", "😔 Sad", "😰 Anxious", "😡 Stressed", "😴 Tired"]
MOOD_COLORS = {
    "😊 Happy":   ACCENT_GREE,
    "😌 Calm":    ACCENT_TEAL,
    "😔 Sad":     ACCENT_BLUE,
    "😰 Anxious": ACCENT_YELL,
    "😡 Stressed":ACCENT_PINK,
    "😴 Tired":   ACCENT_PURP,
}

BREATHING_STEPS = [
    ("Breathe IN", 4, ACCENT_BLUE),
    ("Hold", 4, ACCENT_PURP),
    ("Breathe OUT", 6, ACCENT_TEAL),
    ("Hold", 2, ACCENT_YELL),
]

BOT_RESPONSES = {
    "happy":   ["That's wonderful! Keep that positive energy going! 🌟",
                "So glad to hear that! What made you feel this way?"],
    "sad":     ["I'm sorry you're feeling down. Remember, it's okay to feel this way 💙",
                "Have you tried going for a short walk or calling a friend?"],
    "anxious": ["Take a deep breath. You're safe right now. 🌿",
                "Try our breathing exercise — it really helps with anxiety!"],
    "stressed":["Stress is tough. Let's break things down one step at a time. 🧩",
                "Have you taken a break recently? Even 5 minutes helps."],
    "tired":   ["Rest is important! Make sure you're getting 7-8 hours of sleep 😴",
                "A short power nap (20 min) can do wonders!"],
    "default": ["I hear you. Tell me more about how you're feeling.",
                "How can I support you today? 💬",
                "You're not alone. I'm here to listen. 🤝"],
}

TIPS = [
    "💧 Drink a glass of water right now.",
    "🚶 A 10-minute walk can boost your mood.",
    "📵 Take a 30-minute break from screens.",
    "🙏 Write down 3 things you're grateful for.",
    "🎵 Listen to your favourite song.",
    "📞 Reach out to a friend or family member.",
    "🧘 Try 5 minutes of deep breathing.",
    "🌳 Spend some time in nature today.",
    "📓 Journal your thoughts for 5 minutes.",
    "😴 Go to bed 30 minutes earlier tonight.",
]

# ─────────────────────────────────────────────
#  HELPER: ROUNDED RECTANGLE ON CANVAS
# ─────────────────────────────────────────────
def rounded_rect(canvas, x1, y1, x2, y2, r=18, **kwargs):
    pts = [
        x1+r, y1,   x2-r, y1,
        x2, y1,     x2, y1+r,
        x2, y2-r,   x2, y2,
        x2-r, y2,   x1+r, y2,
        x1, y2,     x1, y2-r,
        x1, y1+r,   x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)

# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class MindCareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MindCare – Mental Health App")
        self.root.geometry("480x780")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_DARK)

        # Try to load nice fonts (fall back gracefully)
        self.font_title  = ("Helvetica", 26, "bold")
        self.font_head   = ("Helvetica", 18, "bold")
        self.font_sub    = ("Helvetica", 13, "bold")
        self.font_body   = ("Helvetica", 12)
        self.font_small  = ("Helvetica", 10)
        self.font_big    = ("Helvetica", 40, "bold")
        self.font_emoji  = ("Helvetica", 28)

        self.container = tk.Frame(self.root, bg=BG_DARK)
        self.container.pack(fill="both", expand=True)

        self.show_login()

    # ── CLEAR SCREEN ──────────────────────────
    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    # ── GRADIENT HEADER CANVAS ────────────────
    def make_header(self, parent, title, subtitle="", height=130):
        c = tk.Canvas(parent, width=480, height=height, bg=BG_DARK,
                      highlightthickness=0)
        c.pack(fill="x")
        # Gradient-like bands
        colors = ["#7209B7","#560BAD","#480CA8","#3A0CA3","#3F37C9",
                  "#4361EE","#4CC9F0"]
        band = height // len(colors)
        for i, col in enumerate(colors):
            c.create_rectangle(0, i*band, 480, (i+1)*band+2, fill=col, outline="")
        c.create_text(240, height//2-12, text=title, font=self.font_title,
                      fill=TEXT_WHITE, anchor="center")
        if subtitle:
            c.create_text(240, height//2+22, text=subtitle, font=self.font_small,
                          fill="#C0C0FF", anchor="center")
        return c

    # ── COLOURED BUTTON ───────────────────────
    def btn(self, parent, text, cmd, color=ACCENT_BLUE, fg=TEXT_DARK, w=300, h=44):
        f = tk.Frame(parent, bg=BG_DARK)
        f.pack(pady=6)
        c = tk.Canvas(f, width=w, height=h, bg=BG_DARK, highlightthickness=0)
        c.pack()
        rr = rounded_rect(c, 2, 2, w-2, h-2, r=h//2, fill=color, outline="")
        txt = c.create_text(w//2, h//2, text=text, font=self.font_sub, fill=fg)
        def on_click(e): cmd()
        def on_enter(e): c.itemconfig(rr, fill=self._lighten(color))
        def on_leave(e): c.itemconfig(rr, fill=color)
        for item in (rr, txt):
            c.tag_bind(item, "<Button-1>", on_click)
            c.tag_bind(item, "<Enter>", on_enter)
            c.tag_bind(item, "<Leave>", on_leave)
        return c

    def _lighten(self, hex_color):
        r = min(255, int(hex_color[1:3], 16) + 30)
        g = min(255, int(hex_color[3:5], 16) + 30)
        b = min(255, int(hex_color[5:7], 16) + 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── STYLED ENTRY ──────────────────────────
    def entry(self, parent, placeholder="", show=""):
        f = tk.Frame(parent, bg=ACCENT_BLUE, padx=2, pady=2)
        f.pack(pady=5)
        e = tk.Entry(f, width=30, font=self.font_body,
                     bg=BG_CARD2, fg=TEXT_WHITE,
                     insertbackground=TEXT_WHITE,
                     relief="flat", show=show)
        e.pack(ipady=8, ipadx=8)
        e.insert(0, placeholder)
        def on_focus_in(ev):
            if e.get() == placeholder:
                e.delete(0, "end")
                e.config(fg=TEXT_WHITE)
        def on_focus_out(ev):
            if e.get() == "":
                e.insert(0, placeholder)
                e.config(fg=TEXT_GREY)
        e.config(fg=TEXT_GREY)
        e.bind("<FocusIn>", on_focus_in)
        e.bind("<FocusOut>", on_focus_out)
        return e

    # ── CARD FRAME ────────────────────────────
    def card(self, parent, pad=16):
        f = tk.Frame(parent, bg=BG_CARD, bd=0, relief="flat")
        f.pack(fill="x", padx=20, pady=8)
        inner = tk.Frame(f, bg=BG_CARD, padx=pad, pady=pad)
        inner.pack(fill="x")
        return inner

    # ═══════════════════════════════════════════
    #  LOGIN SCREEN
    # ═══════════════════════════════════════════
    def show_login(self):
        self.clear()
        self.make_header(self.container, "🧠 MindCare",
                         "Your personal mental wellness companion")

        tk.Label(self.container, text="Welcome Back",
                 font=self.font_head, bg=BG_DARK, fg=TEXT_WHITE).pack(pady=(20,4))
        tk.Label(self.container, text="Sign in to continue your journey",
                 font=self.font_small, bg=BG_DARK, fg=TEXT_GREY).pack(pady=(0,16))

        self.login_email = self.entry(self.container, "Email address")
        self.login_pass  = self.entry(self.container, "Password", show="•")

        self.btn(self.container, "Sign In", self._do_login, ACCENT_BLUE, TEXT_DARK)
        tk.Label(self.container, text="─── or ───",
                 font=self.font_small, bg=BG_DARK, fg=TEXT_GREY).pack(pady=4)
        self.btn(self.container, "Create Account", self.show_signup,
                 ACCENT_PINK, TEXT_WHITE)

        # Demo tip
        tip = tk.Frame(self.container, bg=BG_CARD, padx=12, pady=8)
        tip.pack(fill="x", padx=40, pady=20)
        tk.Label(tip, text="💡 Demo: use any email + password to register",
                 font=self.font_small, bg=BG_CARD, fg=ACCENT_YELL,
                 wraplength=350).pack()

    def _do_login(self):
        email = self.login_email.get().strip()
        pwd   = self.login_pass.get().strip()
        if email in ("Email address", "") or pwd in ("Password", ""):
            messagebox.showerror("Error", "Please enter email and password.")
            return
        if email not in users:
            messagebox.showerror("Error", "Account not found. Please sign up.")
            return
        if users[email]["password"] != pwd:
            messagebox.showerror("Error", "Incorrect password.")
            return
        current_user[0] = email
        self.show_dashboard()

    # ═══════════════════════════════════════════
    #  SIGNUP SCREEN
    # ═══════════════════════════════════════════
    def show_signup(self):
        self.clear()
        self.make_header(self.container, "Create Account", "Join MindCare today 🌱")

        scroll_frame = self._scrollable(self.container)

        tk.Label(scroll_frame, text="Name", font=self.font_small,
                 bg=BG_DARK, fg=TEXT_GREY).pack()
        self.su_name  = self.entry(scroll_frame, "Your full name")
        tk.Label(scroll_frame, text="Email", font=self.font_small,
                 bg=BG_DARK, fg=TEXT_GREY).pack()
        self.su_email = self.entry(scroll_frame, "your@email.com")
        tk.Label(scroll_frame, text="Password", font=self.font_small,
                 bg=BG_DARK, fg=TEXT_GREY).pack()
        self.su_pass  = self.entry(scroll_frame, "Create password", show="•")
        tk.Label(scroll_frame, text="Age", font=self.font_small,
                 bg=BG_DARK, fg=TEXT_GREY).pack()
        self.su_age   = self.entry(scroll_frame, "Your age")

        self.btn(scroll_frame, "Create Account", self._do_signup,
                 ACCENT_GREE, TEXT_DARK)
        self.btn(scroll_frame, "Back to Login", self.show_login,
                 BG_CARD2, TEXT_WHITE, w=200)

    def _do_signup(self):
        name  = self.su_name.get().strip()
        email = self.su_email.get().strip()
        pwd   = self.su_pass.get().strip()
        age   = self.su_age.get().strip()
        if any(v in ("", "Your full name", "your@email.com",
                     "Create password", "Your age")
               for v in [name, email, pwd, age]):
            messagebox.showerror("Error", "Please fill all fields.")
            return
        if email in users:
            messagebox.showerror("Error", "Account already exists.")
            return
        users[email] = {"name": name, "password": pwd, "age": age}
        mood_logs[email] = []
        chat_history[email] = []
        messagebox.showinfo("Success", f"Welcome, {name}! Please log in.")
        self.show_login()

    # ═══════════════════════════════════════════
    #  DASHBOARD
    # ═══════════════════════════════════════════
    def show_dashboard(self):
        self.clear()
        u = users[current_user[0]]
        name = u["name"].split()[0]

        self.make_header(self.container, f"Hi, {name}! 👋",
                         "How are you doing today?", height=110)

        # ── Risk Score Card ──────────────────
        score = self._compute_risk()
        color = ACCENT_GREE if score < 35 else ACCENT_YELL if score < 65 else ACCENT_PINK
        cat   = "Great 🟢" if score < 35 else "Moderate 🟡" if score < 65 else "High Risk 🔴"

        sc = self.card(self.container)
        tk.Label(sc, text="Your Wellness Score",
                 font=self.font_sub, bg=BG_CARD, fg=TEXT_GREY).pack()
        tk.Label(sc, text=f"{score}", font=self.font_big,
                 bg=BG_CARD, fg=color).pack()
        tk.Label(sc, text=cat, font=self.font_sub,
                 bg=BG_CARD, fg=color).pack()
        self._score_bar(sc, score, color)

        # ── Daily Tip ─────────────────────────
        tip_card = self.card(self.container)
        tk.Label(tip_card, text="💡 Today's Tip",
                 font=self.font_sub, bg=BG_CARD, fg=ACCENT_YELL).pack(anchor="w")
        tk.Label(tip_card, text=random.choice(TIPS),
                 font=self.font_body, bg=BG_CARD, fg=TEXT_WHITE,
                 wraplength=380, justify="left").pack(anchor="w", pady=4)

        # ── Nav Buttons ───────────────────────
        nav = tk.Frame(self.container, bg=BG_DARK)
        nav.pack(pady=10)
        btns = [
            ("😊\nMood Log",   self.show_mood_log,    ACCENT_PURP),
            ("🤖\nChatbot",    self.show_chatbot,     ACCENT_BLUE),
            ("🌬️\nBreathing",  self.show_breathing,   ACCENT_TEAL),
            ("📊\nHistory",    self.show_history,     ACCENT_ORAN),
        ]
        for i, (label, cmd, col) in enumerate(btns):
            c = tk.Canvas(nav, width=100, height=90, bg=BG_DARK,
                          highlightthickness=0)
            c.grid(row=0, column=i, padx=5)
            rr = rounded_rect(c, 4, 4, 96, 86, r=16, fill=col, outline="")
            txt = c.create_text(50, 46, text=label, font=("Helvetica", 11, "bold"),
                                fill=TEXT_WHITE, justify="center")
            for item in (rr, txt):
                c.tag_bind(item, "<Button-1>", lambda e, f=cmd: f())

        self.btn(self.container, "Sign Out", self._logout,
                 BG_CARD2, TEXT_GREY, w=180, h=36)

    def _logout(self):
        current_user[0] = None
        self.show_login()

    def _compute_risk(self):
        logs = mood_logs.get(current_user[0], [])
        if not logs:
            return random.randint(20, 50)
        last = logs[-1][1]
        base = {"😊 Happy": 15, "😌 Calm": 20, "😔 Sad": 65,
                "😰 Anxious": 72, "😡 Stressed": 78, "😴 Tired": 55}
        return base.get(last, 40) + random.randint(-5, 5)

    def _score_bar(self, parent, score, color):
        c = tk.Canvas(parent, width=340, height=20, bg=BG_CARD2,
                      highlightthickness=0)
        c.pack(pady=8)
        w = int(340 * score / 100)
        c.create_rectangle(0, 0, 340, 20, fill=BG_CARD2, outline="")
        c.create_rectangle(0, 0, w, 20, fill=color, outline="")

    # ═══════════════════════════════════════════
    #  MOOD LOG
    # ═══════════════════════════════════════════
    def show_mood_log(self):
        self.clear()
        self.make_header(self.container, "😊 Mood Log",
                         "How are you feeling right now?", height=100)

        self.selected_mood = tk.StringVar(value="")

        mf = tk.Frame(self.container, bg=BG_DARK)
        mf.pack(pady=14)
        for i, mood in enumerate(MOODS):
            col = MOOD_COLORS[mood]
            c = tk.Canvas(mf, width=130, height=56, bg=BG_DARK,
                          highlightthickness=0)
            c.grid(row=i//2, column=i%2, padx=8, pady=6)
            rr = rounded_rect(c, 3, 3, 127, 53, r=16, fill=col, outline="")
            txt = c.create_text(65, 28, text=mood,
                                font=("Helvetica", 12, "bold"), fill=TEXT_WHITE)
            def pick(e, m=mood, canvas=c, rect=rr):
                self.selected_mood.set(m)
                # Reset all others
                for ch in mf.winfo_children():
                    ch.itemconfig(1, outline="")
                canvas.itemconfig(rect, outline=TEXT_WHITE, width=3)
            for item in (rr, txt):
                c.tag_bind(item, "<Button-1>", pick)

        tk.Label(self.container, text="Add a note (optional):",
                 font=self.font_small, bg=BG_DARK, fg=TEXT_GREY).pack()
        self.mood_note = tk.Text(self.container, width=38, height=4,
                                 font=self.font_body, bg=BG_CARD2,
                                 fg=TEXT_WHITE, insertbackground=TEXT_WHITE,
                                 relief="flat")
        self.mood_note.pack(pady=6, padx=20)

        self.btn(self.container, "Save Mood", self._save_mood,
                 ACCENT_PINK, TEXT_WHITE)
        self.btn(self.container, "← Back", self.show_dashboard,
                 BG_CARD2, TEXT_WHITE, w=180, h=36)

    def _save_mood(self):
        mood = self.selected_mood.get()
        if not mood:
            messagebox.showerror("Error", "Please select a mood first.")
            return
        note = self.mood_note.get("1.0", "end").strip()
        ts   = time.strftime("%d %b %Y  %H:%M")
        mood_logs[current_user[0]].append((ts, mood, note))
        messagebox.showinfo("Saved!", f"Mood logged: {mood} ✅")
        self.show_dashboard()

    # ═══════════════════════════════════════════
    #  CHATBOT
    # ═══════════════════════════════════════════
    def show_chatbot(self):
        self.clear()
        self.make_header(self.container, "🤖 MindBot",
                         "I'm here to listen", height=100)

        chat_frame = tk.Frame(self.container, bg=BG_DARK)
        chat_frame.pack(fill="both", expand=True, padx=16)

        self.chat_canvas = tk.Canvas(chat_frame, bg=BG_DARK,
                                     highlightthickness=0)
        scroll = tk.Scrollbar(chat_frame, orient="vertical",
                              command=self.chat_canvas.yview)
        self.chat_canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.chat_inner = tk.Frame(self.chat_canvas, bg=BG_DARK)
        self.chat_canvas.create_window((0, 0), window=self.chat_inner,
                                       anchor="nw", width=420)
        self.chat_inner.bind("<Configure>",
            lambda e: self.chat_canvas.configure(
                scrollregion=self.chat_canvas.bbox("all")))

        # Restore history
        for sender, text in chat_history.get(current_user[0], []):
            self._add_bubble(sender, text)

        if not chat_history.get(current_user[0]):
            name = users[current_user[0]]["name"].split()[0]
            self._add_bubble("bot",
                f"Hi {name}! 👋 I'm MindBot. Tell me how you're feeling today.")

        # Input row
        inp = tk.Frame(self.container, bg=BG_CARD, pady=8)
        inp.pack(fill="x", side="bottom")
        self.chat_entry = tk.Entry(inp, font=self.font_body, bg=BG_CARD2,
                                   fg=TEXT_WHITE, insertbackground=TEXT_WHITE,
                                   relief="flat", width=30)
        self.chat_entry.pack(side="left", ipady=8, ipadx=8, padx=(12,4))
        self.chat_entry.bind("<Return>", lambda e: self._send_chat())

        send_c = tk.Canvas(inp, width=60, height=40, bg=BG_CARD,
                           highlightthickness=0)
        send_c.pack(side="left", padx=4)
        rounded_rect(send_c, 2, 2, 58, 38, r=10, fill=ACCENT_BLUE, outline="")
        send_c.create_text(30, 20, text="Send", font=("Helvetica", 11, "bold"),
                           fill=TEXT_DARK)
        send_c.bind("<Button-1>", lambda e: self._send_chat())

        back_c = tk.Canvas(inp, width=60, height=40, bg=BG_CARD,
                           highlightthickness=0)
        back_c.pack(side="left", padx=4)
        rounded_rect(back_c, 2, 2, 58, 38, r=10, fill=BG_CARD2, outline="")
        back_c.create_text(30, 20, text="Back", font=("Helvetica", 11, "bold"),
                           fill=TEXT_GREY)
        back_c.bind("<Button-1>", lambda e: self.show_dashboard())

    def _add_bubble(self, sender, text):
        is_bot = sender == "bot"
        row = tk.Frame(self.chat_inner, bg=BG_DARK)
        row.pack(fill="x", pady=4, padx=8)
        anchor = "w" if is_bot else "e"
        bg     = BG_CARD if is_bot else ACCENT_PURP
        fg     = TEXT_WHITE
        prefix = "🤖 " if is_bot else "You "
        lbl = tk.Label(row, text=prefix + text, font=self.font_body,
                       bg=bg, fg=fg, wraplength=300, justify="left",
                       padx=12, pady=8)
        lbl.pack(anchor=anchor)

    def _send_chat(self):
        msg = self.chat_entry.get().strip()
        if not msg:
            return
        self.chat_entry.delete(0, "end")
        self._add_bubble("user", msg)
        chat_history[current_user[0]].append(("user", msg))

        ml = msg.lower()
        key = "default"
        for k in ["happy", "sad", "anxious", "stressed", "tired"]:
            if k in ml:
                key = k
                break
        reply = random.choice(BOT_RESPONSES[key])
        self.root.after(600, lambda: self._bot_reply(reply))

    def _bot_reply(self, text):
        self._add_bubble("bot", text)
        chat_history[current_user[0]].append(("bot", text))
        self.chat_canvas.yview_moveto(1.0)

    # ═══════════════════════════════════════════
    #  BREATHING EXERCISE
    # ═══════════════════════════════════════════
    def show_breathing(self):
        self.clear()
        self.make_header(self.container, "🌬️ Breathing",
                         "4-4-6-2 Box Breathing", height=100)

        self.breath_running = False
        self.breath_step    = 0
        self.breath_tick    = 0

        self.breath_canvas = tk.Canvas(self.container, width=320, height=320,
                                       bg=BG_DARK, highlightthickness=0)
        self.breath_canvas.pack(pady=10)

        self._draw_breath_circle(ACCENT_BLUE, "Press Start", "")

        self.breath_label = tk.Label(self.container, text="",
                                     font=self.font_sub, bg=BG_DARK,
                                     fg=TEXT_WHITE)
        self.breath_label.pack()

        bf = tk.Frame(self.container, bg=BG_DARK)
        bf.pack(pady=10)
        self.start_btn_c = tk.Canvas(bf, width=140, height=50, bg=BG_DARK,
                                     highlightthickness=0)
        self.start_btn_c.pack(side="left", padx=8)
        rounded_rect(self.start_btn_c, 2, 2, 138, 48, r=14, fill=ACCENT_GREE, outline="")
        self.start_btn_c.create_text(70, 25, text="▶ Start",
                                     font=self.font_sub, fill=TEXT_DARK)
        self.start_btn_c.bind("<Button-1>", lambda e: self._start_breathing())

        stop_c = tk.Canvas(bf, width=140, height=50, bg=BG_DARK,
                           highlightthickness=0)
        stop_c.pack(side="left", padx=8)
        rounded_rect(stop_c, 2, 2, 138, 48, r=14, fill=ACCENT_PINK, outline="")
        stop_c.create_text(70, 25, text="■ Stop", font=self.font_sub,
                           fill=TEXT_WHITE)
        stop_c.bind("<Button-1>", lambda e: self._stop_breathing())

        self.btn(self.container, "← Back", self.show_dashboard,
                 BG_CARD2, TEXT_WHITE, w=180, h=36)

    def _draw_breath_circle(self, color, label, counter):
        c = self.breath_canvas
        c.delete("all")
        # Outer glow rings
        for i in range(5, 0, -1):
            alpha_color = color
            c.create_oval(160-100-i*6, 160-100-i*6,
                          160+100+i*6, 160+100+i*6,
                          fill="", outline=color, width=1)
        # Main circle
        c.create_oval(60, 60, 260, 260, fill=color, outline="")
        c.create_text(160, 148, text=label,
                      font=("Helvetica", 18, "bold"), fill=TEXT_WHITE)
        c.create_text(160, 190, text=counter,
                      font=("Helvetica", 36, "bold"), fill=TEXT_WHITE)

    def _start_breathing(self):
        self.breath_running = True
        self.breath_step    = 0
        self.breath_tick    = 0
        self._breath_tick()

    def _stop_breathing(self):
        self.breath_running = False
        self._draw_breath_circle(ACCENT_BLUE, "Paused", "")
        self.breath_label.config(text="")

    def _breath_tick(self):
        if not self.breath_running:
            return
        label, duration, color = BREATHING_STEPS[self.breath_step]
        remaining = duration - self.breath_tick
        self._draw_breath_circle(color, label, str(remaining))
        self.breath_label.config(text=f"Step {self.breath_step+1} of {len(BREATHING_STEPS)}")

        self.breath_tick += 1
        if self.breath_tick > duration:
            self.breath_tick = 0
            self.breath_step = (self.breath_step + 1) % len(BREATHING_STEPS)

        self.root.after(1000, self._breath_tick)

    # ═══════════════════════════════════════════
    #  HISTORY
    # ═══════════════════════════════════════════
    def show_history(self):
        self.clear()
        self.make_header(self.container, "📊 Mood History",
                         "Your emotional journey", height=100)

        logs = mood_logs.get(current_user[0], [])

        if not logs:
            tk.Label(self.container, text="No mood entries yet.\nLog your first mood!",
                     font=self.font_body, bg=BG_DARK, fg=TEXT_GREY,
                     justify="center").pack(pady=40)
        else:
            # Mini bar chart (last 7 entries)
            self._draw_chart(logs[-7:])

            scroll_c = tk.Canvas(self.container, bg=BG_DARK,
                                 highlightthickness=0, height=300)
            scroll_c.pack(fill="both", expand=True, padx=16)
            vsb = tk.Scrollbar(self.container, orient="vertical",
                               command=scroll_c.yview)
            scroll_c.configure(yscrollcommand=vsb.set)

            inner = tk.Frame(scroll_c, bg=BG_DARK)
            scroll_c.create_window((0,0), window=inner, anchor="nw", width=440)
            inner.bind("<Configure>",
                lambda e: scroll_c.configure(
                    scrollregion=scroll_c.bbox("all")))

            for ts, mood, note in reversed(logs):
                col = MOOD_COLORS.get(mood, ACCENT_BLUE)
                row = tk.Frame(inner, bg=BG_CARD, padx=12, pady=8)
                row.pack(fill="x", pady=4, padx=4)
                tk.Label(row, text=mood, font=self.font_sub,
                         bg=BG_CARD, fg=col).pack(anchor="w")
                tk.Label(row, text=ts, font=self.font_small,
                         bg=BG_CARD, fg=TEXT_GREY).pack(anchor="w")
                if note:
                    tk.Label(row, text=note, font=self.font_body,
                             bg=BG_CARD, fg=TEXT_WHITE,
                             wraplength=380, justify="left").pack(anchor="w")

        self.btn(self.container, "← Back", self.show_dashboard,
                 BG_CARD2, TEXT_WHITE, w=180, h=36)

    def _draw_chart(self, logs):
        c = tk.Canvas(self.container, width=440, height=130,
                      bg=BG_CARD, highlightthickness=0)
        c.pack(padx=20, pady=8)
        mood_heights = {
            "😊 Happy": 10, "😌 Calm": 20, "😴 Tired": 50,
            "😔 Sad": 70, "😰 Anxious": 80, "😡 Stressed": 90,
        }
        n = len(logs)
        bar_w = 420 // max(n, 1) - 8
        for i, (ts, mood, _) in enumerate(logs):
            x = 20 + i * (bar_w + 8)
            h = mood_heights.get(mood, 50)
            bar_h = int(h * 0.8)
            col = MOOD_COLORS.get(mood, ACCENT_BLUE)
            c.create_rectangle(x, 110-bar_h, x+bar_w, 110,
                               fill=col, outline="")
            c.create_text(x+bar_w//2, 120, text=mood[0],
                          font=("Helvetica", 14), fill=col)
        c.create_text(220, 10, text="Mood Chart (recent entries)",
                      font=self.font_small, fill=TEXT_GREY)

    # ─────────────────────────────────────────
    #  SCROLLABLE FRAME HELPER
    # ─────────────────────────────────────────
    def _scrollable(self, parent):
        canvas = tk.Canvas(parent, bg=BG_DARK, highlightthickness=0, height=580)
        canvas.pack(fill="both", expand=True)
        inner = tk.Frame(canvas, bg=BG_DARK)
        canvas.create_window((240, 0), window=inner, anchor="n", width=460)
        inner.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        vsb = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        return inner


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = MindCareApp(root)
    root.mainloop()