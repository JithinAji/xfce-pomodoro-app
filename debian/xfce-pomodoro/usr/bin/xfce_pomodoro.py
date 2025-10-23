#!/usr/bin/env python3
"""
xfce_pomodoro.py
A small Pomodoro tray app for XFCE (AppIndicator + GTK3 + GLib).
Features:
 - Start / Pause / Reset
 - Auto-switch Work <-> Break
 - Desktop notifications
 - Daily stats (saved to ~/.local/share/xfce_pomodoro/stats.json)
 - Simple settings (work/break minutes)
"""

import os
import json
import time
from datetime import date
import signal

import gi
gi.require_version("Gtk", "3.0")

# Try Ayatana first, then fallback to AppIndicator3
try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3 as AppIndicator3
except (ImportError, ValueError):
    gi.require_version("AppIndicator3", "0.1")
    from gi.repository import AppIndicator3

from gi.repository import Gtk, GLib, Notify

# -------------------------
# Configurable defaults
# -------------------------
DEFAULT_WORK_MIN = 25
DEFAULT_BREAK_MIN = 5
TICK_SECONDS = 1  # update interval in seconds
DATA_DIR = os.path.expanduser("~/.local/share/xfce_pomodoro")
STATS_FILE = os.path.join(DATA_DIR, "stats.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
APP_ID = "xfce-pomodoro"


# -------------------------
# Utilities: storage & helpers
# -------------------------
def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def load_json(path, default):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    ensure_data_dir()
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def today_key():
    return date.today().isoformat()


# -------------------------
# Notification helper
# -------------------------
def notify(title, body):
    try:
        Notify.init(APP_ID)
        n = Notify.Notification.new(title, body)
        n.set_timeout(5000)
        n.show()
    except Exception:
        pass


# -------------------------
# Pomodoro core class
# -------------------------
class PomodoroApp:
    def __init__(self):
        ensure_data_dir()
        self.config = load_json(CONFIG_FILE, {
            "work_min": DEFAULT_WORK_MIN,
            "break_min": DEFAULT_BREAK_MIN
        })

        # runtime state
        self.is_running = False
        self.is_paused = False
        self.is_on_break = False
        self.remaining = int(self.config["work_min"] * 60)
        self._last_tick = time.time()

        # load stats
        self.stats = load_json(STATS_FILE, {})
        if today_key() not in self.stats:
            self.stats[today_key()] = {"pomodoros": 0}

        # AppIndicator
        self.ind = AppIndicator3.Indicator.new(
            "xfce-pomodoro",
            "alarm-symbolic",
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.ind.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        self.ind.set_label(self._label_text(), "")

        # Build menu
        self.menu = Gtk.Menu()

        self.label_item = Gtk.MenuItem(label=self._menu_label())
        self.label_item.set_sensitive(False)
        self.menu.append(self.label_item)

        self.start_item = Gtk.MenuItem(label="Start 🍅")
        self.start_item.connect("activate", self.start)
        self.menu.append(self.start_item)

        self.pause_item = Gtk.MenuItem(label="Pause ⏸️")
        self.pause_item.connect("activate", self.toggle_pause)
        self.menu.append(self.pause_item)

        self.reset_item = Gtk.MenuItem(label="Reset 🔄")
        self.reset_item.connect("activate", self.reset)
        self.menu.append(self.reset_item)

        self.settings_item = Gtk.MenuItem(label="Settings ⚙️")
        self.settings_item.connect("activate", self.open_settings)
        self.menu.append(self.settings_item)

        self.stats_item = Gtk.MenuItem(label=self._stats_label())
        self.stats_item.set_sensitive(False)
        self.menu.append(self.stats_item)

        sep = Gtk.SeparatorMenuItem()
        self.menu.append(sep)

        quit_item = Gtk.MenuItem(label="Quit ❌")
        quit_item.connect("activate", self.quit)
        self.menu.append(quit_item)

        self.menu.show_all()
        self.ind.set_menu(self.menu)

        # start ticking
        GLib.timeout_add_seconds(TICK_SECONDS, self._tick)

    # -------------------------
    # Labels & UI helpers
    # -------------------------
    def _label_text(self):
        mode = "☕" if self.is_on_break else "🍅"
        mins, secs = divmod(self.remaining, 60)
        return f"{mode} {mins:02d}:{secs:02d}"

    def _menu_label(self):
        state = "Break" if self.is_on_break else "Work"
        status = "Paused" if self.is_paused else ("Running" if self.is_running else "Stopped")
        return f"{state} — {status}\nSession: {self._label_text()}"

    def _stats_label(self):
        return f"Today: {self.stats.get(today_key(), {}).get('pomodoros', 0)} pomodoros"

    def _update_menu_labels(self):
        self.ind.set_label(self._label_text(), "")
        self.label_item.set_label(self._menu_label())
        self.stats_item.set_label(self._stats_label())

    # -------------------------
    # Actions
    # -------------------------
    def start(self, *_):
        if not self.is_running:
            self.is_running = True
            self.is_paused = False
            if self.remaining <= 0:
                self.remaining = int(
                    (self.config["work_min"] if not self.is_on_break else self.config["break_min"]) * 60
                )
        self.pause_item.set_label("Pause ⏸️")
        notify("Pomodoro", "Started." if not self.is_on_break else "Break started.")
        self._update_menu_labels()

    def toggle_pause(self, *_):
        if not self.is_running:
            self.start()
            return

        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_item.set_label("Resume ▶️")
            notify("Pomodoro", "Paused.")
        else:
            self.pause_item.set_label("Pause ⏸️")
            notify("Pomodoro", "Resumed.")

        self._update_menu_labels()

    def reset(self, *_):
        self.is_running = False
        self.is_paused = False
        self.is_on_break = False
        self.remaining = int(self.config["work_min"] * 60)
        self.pause_item.set_label("Pause ⏸️")
        notify("Pomodoro", "Reset.")
        self._update_menu_labels()

    def quit(self, *_):
        save_json(CONFIG_FILE, self.config)
        save_json(STATS_FILE, self.stats)
        Gtk.main_quit()

    # -------------------------
    # Settings dialog
    # -------------------------
    def open_settings(self, *_):
        dialog = Gtk.Dialog(title="Pomodoro Settings", transient_for=None, flags=0)
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK, Gtk.ResponseType.OK
        )
        box = dialog.get_content_area()
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, margin=12)
        box.add(grid)

        work_label = Gtk.Label(label="Work minutes:", halign=Gtk.Align.START)
        work_adj = Gtk.Adjustment(value=self.config["work_min"], lower=1, upper=180, step_increment=1)
        work_spin = Gtk.SpinButton(adjustment=work_adj, numeric=True)

        break_label = Gtk.Label(label="Break minutes:", halign=Gtk.Align.START)
        break_adj = Gtk.Adjustment(value=self.config["break_min"], lower=1, upper=60, step_increment=1)
        break_spin = Gtk.SpinButton(adjustment=break_adj, numeric=True)

        grid.attach(work_label, 0, 0, 1, 1)
        grid.attach(work_spin, 1, 0, 1, 1)
        grid.attach(break_label, 0, 1, 1, 1)
        grid.attach(break_spin, 1, 1, 1, 1)

        dialog.show_all()
        resp = dialog.run()
        if resp == Gtk.ResponseType.OK:
            self.config["work_min"] = int(work_spin.get_value())
            self.config["break_min"] = int(break_spin.get_value())
            if not self.is_running:
                self.remaining = int(self.config["work_min"] * 60)
            else:
                total = self.config["break_min"] * 60 if self.is_on_break else self.config["work_min"] * 60
                if self.remaining > total:
                    self.remaining = total
            save_json(CONFIG_FILE, self.config)
        dialog.destroy()
        self._update_menu_labels()

    # -------------------------
    # Tick logic
    # -------------------------
    def _tick(self):
        if self.is_running and not self.is_paused:
            now = time.time()
            elapsed = int(now - self._last_tick)
            if elapsed < 1:
                elapsed = 1
            self._last_tick = now
            self.remaining -= elapsed
            if self.remaining <= 0:
                self._on_session_end()
        else:
            self._last_tick = time.time()
        self._update_menu_labels()
        return True

    def _on_session_end(self):
        if not self.is_on_break:
            key = today_key()
            if key not in self.stats:
                self.stats[key] = {"pomodoros": 0}
            self.stats[key]["pomodoros"] += 1
            save_json(STATS_FILE, self.stats)
            notify("Pomodoro", "Work session complete! Time for a break ☕")
            self.is_on_break = True
            self.remaining = int(self.config["break_min"] * 60)
            self.is_running = True
            self.is_paused = False
        else:
            notify("Pomodoro", "Break over. Back to work 🍅")
            self.is_on_break = False
            self.remaining = int(self.config["work_min"] * 60)
            self.is_running = True
            self.is_paused = False


# -------------------------
# Run the app
# -------------------------
def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = PomodoroApp()
    Gtk.main()


if __name__ == "__main__":
    main()
