import ctypes
import os
import time
import tkinter as tk


# Timer durations (in seconds)
WORK_SECONDS = 60 * 60      # 1 hour (3600 seconds)
SNOOZE_SECONDS = 10 * 60    # 10 minutes (600 seconds)
WARNING_SECONDS = 15        # 15 seconds before break
BREAK_SECONDS = 60          # 1 minute (60 seconds)
HOTKEY_KEYS = (0x11, 0x10, 0x51)
GRADIENTS = (
    ("Garden", ("#d8f0db", "#f5edce", "#f8dccc")),
    ("Ocean", ("#ccece9", "#d9e7fa", "#efe0f5")),
    ("Sunset", ("#ffe3b8", "#f8d3c7", "#eedcf0")),
    ("Lavender", ("#e6ddfa", "#dce8f6", "#d7eee8")),
    ("Rose", ("#f9dbe2", "#f7e3cf", "#f3d9ec")),
    ("Citrus", ("#edf2c5", "#fff0c5", "#f5d9bb")),
    ("Coastal", ("#cde7f2", "#ccece8", "#e3e9f8")),
    ("Meadow", ("#d7edce", "#e7edcc", "#f4e3c9")),
    ("Berry", ("#e8d8f2", "#f2d9e6", "#d8e6f4")),
)


def interpolate_color(colors, position):
    position = min(1.0, max(0.0, position)) * (len(colors) - 1)
    index = min(int(position), len(colors) - 2)
    fraction = position - index
    start = colors[index]
    end = colors[index + 1]
    channels = (
        round(int(start[offset : offset + 2], 16) * (1 - fraction)
              + int(end[offset : offset + 2], 16) * fraction)
        for offset in (1, 3, 5)
    )
    return "#" + "".join(f"{channel:02x}" for channel in channels)


class BreakTimer:
    def __init__(self, root):
        self.root = root
        self.timer_id = None
        self.popup = None
        self.warning_canvas = None
        self.warning_countdown_id = None
        self.warning_countdown_item = None
        self.warning_progress_item = None
        self.hotkey_poll_id = None
        self.hotkey_pressed = False
        self.warning_deadline = None
        self.break_window = None
        self.break_canvas = None
        self.break_countdown_id = None
        self.break_deadline = None
        self.countdown_item = None
        self.gradient_index = 0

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
        popup.title("Break Time!")
        popup.resizable(False, False)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.protocol("WM_DELETE_WINDOW", lambda: None)

        width, height = 460, 380
        x = (popup.winfo_screenwidth() - width) // 2
        y = (popup.winfo_screenheight() - height) // 2
        popup.geometry(f"{width}x{height}+{x}+{y}")
        canvas = tk.Canvas(
            popup,
            width=width,
            height=height,
            background="#eff3ea",
            highlightthickness=0,
            bd=0,
        )
        self.warning_canvas = canvas
        canvas.pack()

        colors = GRADIENTS[self.gradient_index][1]
        for y in range(0, height, 3):
            color = interpolate_color(colors, (y + 1.5) / height)
            canvas.create_rectangle(0, y, width, y + 3, fill=color, width=0)

        canvas.create_oval(204, 33, 214, 43, fill="#70a67b", outline="")
        canvas.create_text(
            230, 38, text="A PAUSE FOR YOUR EYES",
            fill="#688172", font=("Segoe UI", 9, "bold"),
        )
        canvas.create_text(
            230, 83, text="Break Time!",
            fill="#263d33", font=("Segoe UI", 22, "bold"),
        )
        canvas.create_text(
            230, 116, text="Give your eyes a moment to rest",
            fill="#7b897f", font=("Segoe UI", 11),
        )
        canvas.create_oval(
            171, 138, 289, 256, outline="#edf1e9", width=8
        )
        self.warning_progress_item = canvas.create_arc(
            171, 138, 289, 256,
            start=90, extent=360, style="arc",
            outline="#79a985", width=8,
        )
        self.warning_countdown_item = canvas.create_text(
            230, 194, text=str(WARNING_SECONDS),
            fill="#304d3c", font=("Segoe UI", 42, "bold"),
        )
        canvas.create_text(
            230, 229, text="SECONDS",
            fill="#849187", font=("Segoe UI", 8, "bold"),
        )

        self.draw_warning_button(canvas, "#527d61")
        canvas.tag_bind("snooze", "<Button-1>", lambda _event: self.snooze())
        canvas.tag_bind(
            "snooze",
            "<Enter>",
            lambda _event: self.draw_warning_button(canvas, "#426d51"),
        )
        canvas.tag_bind(
            "snooze",
            "<Leave>",
            lambda _event: self.draw_warning_button(canvas, "#527d61"),
        )
        canvas.create_text(
            230, 348, text="Ctrl  +  Shift  +  Q     ·     snooze for 10 minutes",
            fill="#839087", font=("Segoe UI", 9),
        )

        self.hotkey_pressed = False
        self.poll_hotkey()
        popup.focus_force()
        self.update_warning_countdown()

    def draw_warning_button(self, canvas, color):
        canvas.delete("snooze")
        points = (
            62, 278, 398, 278, 398, 328, 62, 328,
        )
        canvas.create_polygon(
            *points,
            smooth=True,
            splinesteps=24,
            fill=color,
            outline="",
            tags="snooze",
        )
        canvas.create_text(
            230, 303, text="Snooze for 10 minutes",
            fill="#ffffff", font=("Segoe UI", 11, "bold"), tags="snooze",
        )

    def update_warning_countdown(self):
        self.warning_countdown_id = None
        remaining = max(0, int(self.warning_deadline - time.monotonic() + 0.999))
        self.warning_canvas.itemconfigure(
            self.warning_countdown_item, text=str(remaining)
        )
        self.warning_canvas.itemconfigure(
            self.warning_progress_item,
            extent=-360 * remaining / WARNING_SECONDS,
        )
        if remaining == 0:
            self.start_break()
        else:
            self.warning_countdown_id = self.root.after(
                200, self.update_warning_countdown
            )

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

    def start_break(self):
        self.close_popup()
        self.break_deadline = time.monotonic() + BREAK_SECONDS

        window = tk.Toplevel(self.root)
        self.break_window = window
        window.overrideredirect(True)
        window.attributes("-topmost", True)
        window.protocol("WM_DELETE_WINDOW", lambda: None)
        width = window.winfo_screenwidth()
        height = window.winfo_screenheight()
        window.geometry(f"{width}x{height}+0+0")

        self.break_canvas = tk.Canvas(window, highlightthickness=0, bd=0)
        self.break_canvas.pack(fill="both", expand=True)
        self.break_canvas.bind("<Configure>", self.draw_overlay)
        self.break_canvas.bind("<Button-1>", self.select_gradient)
        window.update_idletasks()
        self.draw_overlay()
        window.focus_force()
        self.update_break_countdown()

    def draw_overlay(self, _event=None):
        if self.break_canvas is None:
            return
        canvas = self.break_canvas
        canvas.delete("all")
        width = max(1, canvas.winfo_width())
        height = max(1, canvas.winfo_height())
        colors = GRADIENTS[self.gradient_index][1]

        for y in range(0, height, 3):
            color = interpolate_color(colors, (y + 1.5) / height)
            canvas.create_rectangle(0, y, width, y + 3, fill=color, width=0)

        canvas.create_text(
            width / 2,
            height * 0.34,
            text="TAKE A MOMENT",
            fill="#40564a",
            font=("Segoe UI", 15, "bold"),
        )
        self.countdown_item = canvas.create_text(
            width / 2,
            height * 0.48,
            text=self.format_countdown(),
            fill="#233b34",
            font=("Segoe UI", 88, "bold"),
        )
        canvas.create_text(
            width / 2,
            height * 0.59,
            text="Look away from the screen and relax your eyes.",
            fill="#526c5d",
            font=("Segoe UI", 17),
        )

        canvas.create_text(
            width / 2,
            height - 108,
            text="CHOOSE A BACKGROUND",
            fill="#526c5d",
            font=("Segoe UI", 10, "bold"),
        )
        slot_width = min(124, (width - 48) / len(GRADIENTS))
        total_width = slot_width * len(GRADIENTS)
        start_x = (width - total_width) / 2
        swatch_width = min(96, slot_width - 12)
        swatch_y = height - 88
        for index, (name, gradient) in enumerate(GRADIENTS):
            center_x = start_x + slot_width * (index + 0.5)
            left = center_x - swatch_width / 2
            right = center_x + swatch_width / 2
            for x in range(int(left), int(right), 3):
                color = interpolate_color(
                    gradient, (x - left) / max(1, swatch_width - 1)
                )
                canvas.create_rectangle(
                    x, swatch_y, min(x + 3, right), swatch_y + 20,
                    fill=color, width=0,
                )
            selected = index == self.gradient_index
            canvas.create_rectangle(
                left,
                swatch_y,
                right,
                swatch_y + 20,
                outline="#233b34" if selected else "#ffffff",
                width=2 if selected else 1,
            )
            canvas.create_text(
                center_x,
                swatch_y + 35,
                text=name,
                fill="#344b3d",
                font=("Segoe UI", 9, "bold" if selected else "normal"),
            )

    def select_gradient(self, event):
        canvas = self.break_canvas
        if canvas is None or event.y < canvas.winfo_height() - 96:
            return
        width = canvas.winfo_width()
        slot_width = min(124, (width - 48) / len(GRADIENTS))
        start_x = (width - slot_width * len(GRADIENTS)) / 2
        index = int((event.x - start_x) / slot_width)
        if 0 <= index < len(GRADIENTS):
            self.gradient_index = index
            self.draw_overlay()

    def format_countdown(self):
        remaining = max(0, int(self.break_deadline - time.monotonic() + 0.999))
        return f"{remaining // 60:02}:{remaining % 60:02}"

    def update_break_countdown(self):
        self.break_countdown_id = None
        remaining = self.break_deadline - time.monotonic()
        if remaining <= 0:
            self.finish_break()
            return
        seconds_left = int(remaining + 0.999)
        if self.countdown_item is not None:
            self.break_canvas.itemconfigure(
                self.countdown_item,
                text=f"{seconds_left // 60:02}:{seconds_left % 60:02}",
            )
        self.break_countdown_id = self.root.after(
            200, self.update_break_countdown
        )

    def finish_break(self):
        if self.break_countdown_id is not None:
            self.root.after_cancel(self.break_countdown_id)
            self.break_countdown_id = None
        if self.break_window is not None:
            self.break_window.destroy()
            self.break_window = None
            self.break_canvas = None
            self.countdown_item = None
        self.schedule(WORK_SECONDS)

    def close_popup(self):
        if self.popup is None:
            return
        if self.warning_countdown_id is not None:
            self.root.after_cancel(self.warning_countdown_id)
            self.warning_countdown_id = None
        if self.hotkey_poll_id is not None:
            self.root.after_cancel(self.hotkey_poll_id)
            self.hotkey_poll_id = None
        self.popup.destroy()
        self.popup = None
        self.warning_canvas = None
        self.warning_countdown_item = None
        self.warning_progress_item = None


def main():
    if os.name != "nt":
        raise OSError("break_timer.pyw is intended to run on Windows.")

    root = tk.Tk()
    root.withdraw()
    BreakTimer(root).start()


if __name__ == "__main__":
    main()
