import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import winsound
import json
import os
from pathlib import Path


CONFIG_FILE = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "work": 25,
    "short_break": 5,
    "long_break": 15,
    "long_break_interval": 4,
    "always_on_top": True,
}


class TomatoTimer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("番茄时钟")
        self.root.geometry("420x520")
        self.root.resizable(False, False)

        self.config = self.load_config()
        self.apply_window_settings()
        self._setup_dark_theme()

        # Timer state
        self.mode = "work"  # work | short_break | long_break
        self.remaining = self.config["work"] * 60
        self.running = False
        self.completed_sessions = 0
        self.current_cycle = 0  # sessions in current long-break cycle

        self._init_ui()
        self.update_display()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ── Config ────────────────────────────────────────────

    def load_config(self):
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                return {**DEFAULT_CONFIG, **data}
            except Exception:
                return DEFAULT_CONFIG.copy()
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        CONFIG_FILE.write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def apply_window_settings(self):
        self.root.attributes("-topmost", self.config["always_on_top"])

    # ── Theme ─────────────────────────────────────────────

    def _setup_dark_theme(self):
        style = ttk.Style()
        style.theme_use("clam")

        bg = "#1e1e1e"
        fg = "#ffffff"
        btn_bg = "#333333"
        select_bg = "#505050"

        self.root.configure(bg=bg)

        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TLabelframe", background=bg, foreground=fg)
        style.configure("TLabelframe.Label", background=bg, foreground=fg)
        style.configure(
            "TButton", background=btn_bg, foreground=fg, bordercolor=btn_bg
        )
        style.map("TButton", background=[("active", select_bg)])
        style.configure(
            "TSpinbox",
            background=bg,
            foreground=fg,
            fieldbackground=btn_bg,
            selectbackground=select_bg,
        )
        style.map(
            "TSpinbox",
            fieldbackground=[("focus", btn_bg)],
            background=[("focus", bg)],
        )
        style.configure("TCheckbutton", background=bg, foreground=fg)
        style.configure("TProgressbar", background="#4CAF50", troughcolor=bg)
        style.configure(
            "StatusBar.TLabel", background=bg, foreground=fg, relief="sunken"
        )

    # ── UI ────────────────────────────────────────────────

    def _init_ui(self):
        # Main container with padding
        main = ttk.Frame(self.root, padding=24)
        main.pack(fill="both", expand=True)

        # ── Title ──
        title = ttk.Label(main, text="🍅 番茄时钟", font=("Segoe UI", 18, "bold"))
        title.pack(pady=(0, 8))

        # ── Mode label ──
        self.mode_label = ttk.Label(main, text="", font=("Segoe UI", 12))
        self.mode_label.pack()

        # ── Timer display ──
        self.timer_label = ttk.Label(
            main, text="25:00", font=("Segoe UI", 64, "bold")
        )
        self.timer_label.pack(pady=(10, 5))

        # ── Progress bar ──
        self.progress = ttk.Progressbar(
            main, length=320, mode="determinate", value=0
        )
        self.progress.pack(pady=(0, 16))

        # ── Control buttons ──
        btn_frame = ttk.Frame(main)
        btn_frame.pack(pady=(0, 16))

        self.start_btn = ttk.Button(
            btn_frame, text="▶ 开始", width=10, command=self.toggle_start
        )
        self.start_btn.pack(side="left", padx=4)

        self.reset_btn = ttk.Button(
            btn_frame, text="⟳ 重置", width=10, command=self.reset_timer
        )
        self.reset_btn.pack(side="left", padx=4)

        self.skip_btn = ttk.Button(
            btn_frame, text="⏭ 跳过", width=10, command=self.skip_phase
        )
        self.skip_btn.pack(side="left", padx=4)

        # ── Session info ──
        self.session_label = ttk.Label(
            main, text="", font=("Segoe UI", 11), foreground="#aaa"
        )
        self.session_label.pack(pady=(4, 2))

        self.completed_label = ttk.Label(
            main, text="", font=("Segoe UI", 11), foreground="#aaa"
        )
        self.completed_label.pack(pady=(0, 12))

        # ── Separator ──
        ttk.Separator(main, orient="horizontal").pack(fill="x", pady=8)

        # ── Settings ──
        settings_frame = ttk.LabelFrame(main, text="⚙ 设置", padding=12)
        settings_frame.pack(fill="x")

        def spin_config(parent, label, key, min_val, max_val):
            row = ttk.Frame(parent)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=12).pack(side="left")
            var = tk.IntVar(value=self.config[key])
            spin = ttk.Spinbox(
                row,
                from_=min_val,
                to=max_val,
                width=5,
                textvariable=var,
                command=lambda: self.on_setting_change(key, var),
            )
            spin.pack(side="left")
            ttk.Label(row, text="分钟").pack(side="left", padx=(4, 0))
            # Bind direct-edit as well
            spin.bind("<FocusOut>", lambda e: self.on_setting_change(key, var))

        spin_config(settings_frame, "工作时长", "work", 1, 180)
        spin_config(settings_frame, "短休息", "short_break", 1, 60)
        spin_config(settings_frame, "长休息", "long_break", 1, 120)
        spin_config(settings_frame, "长休间隔轮次", "long_break_interval", 1, 20)

        # Always on top checkbox
        top_row = ttk.Frame(settings_frame)
        top_row.pack(fill="x", pady=(6, 0))
        self.top_var = tk.BooleanVar(value=self.config["always_on_top"])
        ttk.Checkbutton(
            top_row,
            text="窗口置顶",
            variable=self.top_var,
            command=self.toggle_top,
        ).pack(side="left")

        # ── Status bar ──
        self.status_bar = ttk.Label(
            self.root, text="就绪", style="StatusBar.TLabel", anchor="w"
        )
        self.status_bar.pack(side="bottom", fill="x")

    # ── Actions ───────────────────────────────────────────

    def toggle_start(self):
        if self.running:
            self.pause()
        else:
            self.start()

    def start(self):
        if self.remaining <= 0:
            self.reset_timer()
        self.running = True
        self.start_btn.configure(text="⏸ 暂停")
        self.status_bar.config(text="运行中…")
        threading.Thread(target=self._tick, daemon=True).start()

    def pause(self):
        self.running = False
        self.start_btn.configure(text="▶ 继续")
        self.status_bar.config(text="已暂停")

    def reset_timer(self):
        self.running = False
        self.start_btn.configure(text="▶ 开始")
        self.remaining = self.config[self.mode] * 60
        self.update_display()

    def skip_phase(self):
        self.running = False
        self.start_btn.configure(text="▶ 开始")
        self.on_timer_complete(silent=True)

    def toggle_top(self):
        self.config["always_on_top"] = self.top_var.get()
        self.apply_window_settings()
        self.save_config()

    def on_setting_change(self, key, var):
        try:
            val = int(var.get())
        except (ValueError, tk.TclError):
            return
        clamped = max(1, val)
        var.set(clamped)
        self.config[key] = clamped
        self.save_config()
        # If timer is not running, refresh display with new duration
        if not self.running:
            self.remaining = self.config[self.mode] * 60
            self.update_display()

    def on_close(self):
        self.running = False
        self.save_config()
        self.root.destroy()

    # ── Timer loop ───────────────────────────────────────

    def _tick(self):
        while self.running and self.remaining > 0:
            time.sleep(0.2)
            if not self.running:
                break
            self.remaining = max(0, self.remaining - 0.2)
            # Update UI on main thread – batch every ~200ms
            self.root.after(0, self.update_display)

        if self.running and self.remaining <= 0:
            self.running = False
            self.root.after(0, self.on_timer_complete)

    def update_display(self):
        total = self.config[self.mode] * 60
        mins, secs = divmod(int(self.remaining), 60)
        self.timer_label.config(text=f"{mins:02d}:{secs:02d}")

        pct = ((total - self.remaining) / total) * 100 if total > 0 else 0
        self.progress["value"] = pct

        mode_names = {
            "work": "🎯 工作中",
            "short_break": "☕ 短休息",
            "long_break": "🎉 长休息",
        }
        self.mode_label.config(text=mode_names.get(self.mode, ""))

        color = {"work": "#ff6b6b", "short_break": "#51cf66", "long_break": "#69db7c"}
        self.timer_label.config(foreground=color.get(self.mode, "#333"))

        self.session_label.config(
            text=f"当前轮次: {self.current_cycle + 1} / {self.config['long_break_interval']}"
        )
        self.completed_label.config(text=f"已完成: {self.completed_sessions} 个番茄")

    def on_timer_complete(self, silent=False):
        if not silent:
            self.flash_window()
            self.play_notification()

        if self.mode == "work":
            self.completed_sessions += 1
            self.current_cycle += 1

            if self.current_cycle >= self.config["long_break_interval"]:
                self.mode = "long_break"
                self.current_cycle = 0
                msg = "🎉 工作完成！开始长休息吧！"
            else:
                self.mode = "short_break"
                msg = "✅ 番茄完成！休息一下吧！"

            self.remaining = self.config[self.mode] * 60
            if not silent:
                messagebox.showinfo("番茄时钟", msg)

        else:
            self.mode = "work"
            self.remaining = self.config["work"] * 60
            if not silent:
                messagebox.showinfo("番茄时钟", "休息结束，继续工作！")

        self.update_display()
        self.status_bar.config(text="就绪")

    # ── Notifications ────────────────────────────────────

    def flash_window(self):
        self.root.attributes("-topmost", False)
        self.root.attributes("-topmost", self.config["always_on_top"])

    def play_notification(self):
        for _ in range(3):
            try:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                time.sleep(0.15)
            except Exception:
                break

    # ── Run ──────────────────────────────────────────────

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    TomatoTimer().run()
