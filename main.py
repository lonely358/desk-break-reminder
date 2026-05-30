import json
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


APP_NAME = "Desk Break Reminder"
CONFIG_PATH = Path(__file__).with_name("config.json")

PRESET_MESSAGES = {
    "Drink water": "Time to drink some water.",
    "Stand up": "Time to stand up and move for a few minutes.",
    "Eye break": "Look away from the screen and rest your eyes.",
}

DEFAULT_CONFIG = {
    "hours": 2,
    "minutes": 0,
    "reminder_type": "Stand up",
    "custom_message": "",
    "sound_enabled": True,
}


class ReminderApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("520x430")
        self.minsize(480, 390)
        self.configure(bg="#f5f5f7")

        self.config_data = self.load_config()
        self.timer_job = None
        self.remaining_seconds = 0
        self.is_running = False

        self.hours_var = tk.IntVar(value=self.config_data["hours"])
        self.minutes_var = tk.IntVar(value=self.config_data["minutes"])
        self.type_var = tk.StringVar(value=self.config_data["reminder_type"])
        self.custom_message_var = tk.StringVar(value=self.config_data["custom_message"])
        self.sound_enabled_var = tk.BooleanVar(value=self.config_data["sound_enabled"])
        self.status_var = tk.StringVar(value="Set your interval and start the reminder.")

        self.create_styles()
        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f5f7")
        style.configure("Card.TFrame", background="#ffffff", relief="flat")
        style.configure("TLabel", background="#f5f5f7", foreground="#1d1d1f")
        style.configure("Card.TLabel", background="#ffffff", foreground="#1d1d1f")
        style.configure("Muted.TLabel", background="#ffffff", foreground="#6e6e73")
        style.configure("Accent.TButton", padding=(16, 10), font=("Segoe UI", 10, "bold"))
        style.configure("TCheckbutton", background="#ffffff", foreground="#1d1d1f")
        style.configure("TRadiobutton", background="#ffffff", foreground="#1d1d1f")

    def create_widgets(self):
        root = ttk.Frame(self, padding=24)
        root.pack(fill="both", expand=True)

        ttk.Label(
            root,
            text=APP_NAME,
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            root,
            text="A quiet reminder to drink water, stand up, and avoid sitting too long.",
            foreground="#6e6e73",
        ).pack(anchor="w", pady=(4, 18))

        card = ttk.Frame(root, style="Card.TFrame", padding=22)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Reminder type", style="Card.TLabel", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        type_row = ttk.Frame(card, style="Card.TFrame")
        type_row.pack(fill="x", pady=(8, 18))
        for label in PRESET_MESSAGES:
            ttk.Radiobutton(type_row, text=label, variable=self.type_var, value=label).pack(side="left", padx=(0, 18))

        ttk.Label(card, text="Custom message", style="Card.TLabel", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        custom_entry = ttk.Entry(card, textvariable=self.custom_message_var)
        custom_entry.pack(fill="x", pady=(8, 18))

        interval_row = ttk.Frame(card, style="Card.TFrame")
        interval_row.pack(fill="x", pady=(0, 18))

        ttk.Label(interval_row, text="Hours", style="Card.TLabel", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(interval_row, text="Minutes", style="Card.TLabel", font=("Segoe UI", 11, "bold")).grid(row=0, column=1, sticky="w", padx=(18, 0))

        ttk.Spinbox(interval_row, from_=0, to=12, textvariable=self.hours_var, width=8).grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Spinbox(interval_row, from_=0, to=59, textvariable=self.minutes_var, width=8).grid(row=1, column=1, sticky="w", padx=(18, 0), pady=(8, 0))

        ttk.Checkbutton(card, text="Play a gentle sound", variable=self.sound_enabled_var).pack(anchor="w", pady=(0, 18))

        button_row = ttk.Frame(card, style="Card.TFrame")
        button_row.pack(fill="x")
        self.start_button = ttk.Button(button_row, text="Start Reminder", style="Accent.TButton", command=self.start_timer)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(button_row, text="Stop", command=self.stop_timer, state="disabled")
        self.stop_button.pack(side="left", padx=(10, 0))
        ttk.Button(button_row, text="Test Popup", command=self.show_notification).pack(side="left", padx=(10, 0))

        ttk.Label(card, textvariable=self.status_var, style="Muted.TLabel").pack(anchor="w", pady=(20, 0))

    def load_config(self):
        if not CONFIG_PATH.exists():
            return DEFAULT_CONFIG.copy()

        try:
            with CONFIG_PATH.open("r", encoding="utf-8") as file:
                loaded = json.load(file)
        except (OSError, json.JSONDecodeError):
            return DEFAULT_CONFIG.copy()

        config = DEFAULT_CONFIG.copy()
        config.update({key: loaded.get(key, value) for key, value in DEFAULT_CONFIG.items()})
        return config

    def save_config(self):
        config = {
            "hours": self.hours_var.get(),
            "minutes": self.minutes_var.get(),
            "reminder_type": self.type_var.get(),
            "custom_message": self.custom_message_var.get().strip(),
            "sound_enabled": self.sound_enabled_var.get(),
        }
        with CONFIG_PATH.open("w", encoding="utf-8") as file:
            json.dump(config, file, indent=2)

    def interval_seconds(self):
        hours = max(0, self.hours_var.get())
        minutes = max(0, self.minutes_var.get())
        return (hours * 3600) + (minutes * 60)

    def start_timer(self):
        seconds = self.interval_seconds()
        if seconds <= 0:
            messagebox.showwarning(APP_NAME, "Please set an interval greater than zero.")
            return

        self.save_config()
        self.remaining_seconds = seconds
        self.is_running = True
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.tick()

    def stop_timer(self):
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        self.is_running = False
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.status_var.set("Reminder stopped.")

    def tick(self):
        if not self.is_running:
            return

        if self.remaining_seconds <= 0:
            self.show_notification()
            self.remaining_seconds = self.interval_seconds()

        self.status_var.set(f"Next reminder in {self.format_remaining_time(self.remaining_seconds)}.")
        self.remaining_seconds -= 1
        self.timer_job = self.after(1000, self.tick)

    def selected_message(self):
        custom = self.custom_message_var.get().strip()
        if custom:
            return custom
        return PRESET_MESSAGES.get(self.type_var.get(), PRESET_MESSAGES["Stand up"])

    def show_notification(self):
        if self.sound_enabled_var.get():
            self.bell()

        popup = tk.Toplevel(self)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg="#f5f5f7")

        width = 360
        height = 128
        screen_width = popup.winfo_screenwidth()
        screen_height = popup.winfo_screenheight()
        x = screen_width - width - 28
        y = screen_height - height - 64
        popup.geometry(f"{width}x{height}+{x}+{y}")

        shell = tk.Frame(popup, bg="#ffffff", bd=0, highlightthickness=1, highlightbackground="#d2d2d7")
        shell.pack(fill="both", expand=True)

        tk.Label(
            shell,
            text="Break Reminder",
            bg="#ffffff",
            fg="#1d1d1f",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", padx=18, pady=(16, 3))

        tk.Label(
            shell,
            text=self.selected_message(),
            bg="#ffffff",
            fg="#424245",
            font=("Segoe UI", 10),
            wraplength=310,
            justify="left",
        ).pack(anchor="w", padx=18)

        tk.Button(
            shell,
            text="Done",
            command=popup.destroy,
            bg="#007aff",
            fg="#ffffff",
            activebackground="#0066d6",
            activeforeground="#ffffff",
            relief="flat",
            padx=18,
            pady=4,
        ).pack(anchor="e", padx=18, pady=(10, 0))

        popup.after(12000, popup.destroy)

    @staticmethod
    def format_remaining_time(total_seconds):
        hours, remainder = divmod(max(0, total_seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours}h {minutes}m {seconds}s"
        if minutes:
            return f"{minutes}m {seconds}s"
        return f"{seconds}s"

    def on_close(self):
        self.save_config()
        self.destroy()


def main():
    if sys.platform.startswith("win"):
        os.environ.setdefault("TK_SILENCE_DEPRECATION", "1")

    app = ReminderApp()
    app.mainloop()


if __name__ == "__main__":
    main()
