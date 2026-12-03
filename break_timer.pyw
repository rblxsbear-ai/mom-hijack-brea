import ctypes
import os
import time
import tkinter as tk
from tkinter import messagebox


WORK_SECONDS = 5
SNOOZE_SECONDS = 10 * 60
WARNING_SECONDS = 10
HOTKEY_KEYS = (0x11, 0x10, 0x51)


class BreakTimer:
    def __init__(self, root):
        self.root = root
        self.timer_id = None
        self.popup = None
        self.countdown_id = None
        self.hotkey_poll_id = None
        self.hotkey_pressed = False
        self.warning_deadline = None

    def start(self):
        self.schedule(WORK_SECONDS)
        self.root.mainloop()

    def schedule(self, seconds):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        self.timer_id = self.root.after(seconds * 1000, self.show_warning)

    def show_warning(self):
        self.timer_id = None
        self.warning_deadline = time.monotonic() + WARNING_SECONDS

        popup = tk.Toplevel(self.root)
        self.popup = popup
        popup.title("Time for an eye break")
        popup.resizable(False, False)
        popup.attributes("-topmost", True)
        popup.protocol("WM_DELETE_WINDOW", lambda: None)

        message = tk.Label(
            popup,
            text="Your screen will lock soon.\nPress Ctrl+Shift+Q to snooze for 10 minutes.",
            padx=24,
            pady=16,
            justify="center",
        )
        message.pack()
        self.countdown_label = tk.Label(popup, font=("Segoe UI", 12, "bold"))
        self.countdown_label.pack(pady=(0, 8))
        tk.Button(popup, text="Snooze 10 minutes", command=self.snooze).pack(
            pady=(0, 16)
        )

        popup.update_idletasks()
        x = (popup.winfo_screenwidth() - popup.winfo_width()) // 2
        y = (popup.winfo_screenheight() - popup.winfo_height()) // 2
        popup.geometry(f"+{x}+{y}")
        self.hotkey_pressed = False
        self.poll_hotkey()
        popup.focus_force()
        self.update_countdown()

    def update_countdown(self):
        self.countdown_id = None
        remaining = max(0, int(self.warning_deadline - time.monotonic() + 0.999))
        self.countdown_label.config(text=f"Locking in {remaining} seconds")
        if remaining == 0:
            self.lock_now()
        else:
            self.countdown_id = self.root.after(200, self.update_countdown)

    def poll_hotkey(self):
        self.hotkey_poll_id = None
        pressed = all(
            ctypes.windll.user32.GetAsyncKeyState(key) & 0x8000
            for key in HOTKEY_KEYS
        )
        if pressed and not self.hotkey_pressed:
            self.hotkey_pressed = True
            self.snooze()
            return
        self.hotkey_pressed = pressed
        self.hotkey_poll_id = self.root.after(50, self.poll_hotkey)

    def snooze(self):
        if self.popup is None:
            return
        self.close_popup()
        self.schedule(SNOOZE_SECONDS)

    def lock_now(self):
        self.close_popup()
        if not ctypes.windll.user32.LockWorkStation():
            messagebox.showerror(
                "Screen lock failed",
                "Windows could not lock the workstation.",
                parent=self.root,
            )
        self.schedule(WORK_SECONDS)

    def close_popup(self):
        if self.popup is None:
            return
        if self.countdown_id is not None:
            self.root.after_cancel(self.countdown_id)
            self.countdown_id = None
        if self.hotkey_poll_id is not None:
            self.root.after_cancel(self.hotkey_poll_id)
            self.hotkey_poll_id = None
        self.popup.destroy()
        self.popup = None


def main():
    if os.name != "nt":
        raise OSError("break_timer.pyw is intended to run on Windows.")

    root = tk.Tk()
    root.withdraw()
    BreakTimer(root).start()


if __name__ == "__main__":
    main()
