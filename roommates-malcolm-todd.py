# May 17, 2026
# Lyrics
import tkinter as tk
import pygame
import time
import os


_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOUND_FILE = os.path.join(_SCRIPT_DIR, "roomates.wav")

pygame.mixer.init()
if os.path.exists(SOUND_FILE):
    pygame.mixer.music.load(SOUND_FILE)


LYRICS = [
    (0.7,  "I'm losing the person\nI was when I found you"),
    (5,  "Am I acting different\nwhen I'm not around you?"),
    (9, "I'm being dramatic,\nI say that I'm losing"),
    (14, "I wanna show you all\nthe things I've been doing"),
    (18, "I'm going on dates\nand I'm hanging my head"),
    (22, "I wanna share an apartment,\na room, and a bed"),
    (27, "I wanna tell you I love you,\nbut I cannot reach you"),
    (32, "I'm learning to lose,\nthat's a thing they\ndon't teach you"),
    (41, "I'm losing the person\nI was when I found you"),
    (45, "Am I acting different\nwhen I'm not around you?"),
    (49, "I'm being dramatic,\nI say that I'm losing"),
    (53, "I wanna show you all\nthe things I've been doing"),
    (58, "I'm going on dates\nand I'm hanging my head"),
    (62, "I wanna share an apartment,\na room, and a bed"),
    (63, "I wanna tell you I love you,\nbut I cannot reach you"),
    (63.5, "I'm learning to lose,\nthat's a thing they\ndon't teach you"),
]


BOX_W, BOX_H = 350, 300

FONT = ("Helvetica", 25, "bold")

BG_COLOR = "#fdfdf5"

FG_COLOR = "#111111"


RISE_SPEED = 150

BOTTOM_SPAWN_OFFSET = 0
MAX_LIFE = 6.0
END_HOLD = 4.5


class LyricCard:

    def __init__(self, parent, text, x, y):
        self.parent = parent
        self.glow_windows = []
        self._create_glow(x, y)
        self.win = tk.Toplevel(parent)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=BG_COLOR)

        self.win.geometry(f"{BOX_W}x{BOX_H}+{int(x)}+{int(y)}")
        self.win.resizable(False, False)

        self.full_text = text
        self.label = tk.Label(
            self.win,
            text="",
            font=FONT,
            bg=BG_COLOR,
            fg=FG_COLOR,
            wraplength=BOX_W - 25,
            justify="center",
        )
        self.label.pack(expand=True, fill="both", padx=15, pady=15)

        self.typewriter_index = 0
        self.typewriter_job = None
        self.spawn_time = time.time()
        self._destroyed = False
        self.x = x
        self.y = float(y)
        self.shake_job = None
        self.shake_x = 0
        self.shake_y = 0


        self.is_love_lyric = "I wanna tell you I love you" in text
        self.flip_state = False
        self.flip_job = None

        self.typewriter()
        self.start_flipping()
        if self.is_love_lyric:
            self.start_shaking()


    def _create_glow(self, x, y):
        glow_colors = ("#2b2b2b", "#484848", "#777777")
        for padding, color in zip((18, 12, 6), glow_colors):
            glow = tk.Toplevel(self.parent)
            glow.overrideredirect(True)
            glow.attributes("-topmost", True)
            glow.configure(bg=color)
            glow.geometry(
                f"{BOX_W + padding * 2}x{BOX_H + padding * 2}+"
                f"{int(x - padding)}+{int(y - padding)}"
            )
            glow.attributes("-alpha", 0.18)
            self.glow_windows.append(glow)


    def start_flipping(self):
        self.flip_colors()


    def flip_colors(self):
        if getattr(self, "is_love_lyric", False):
            if self.flip_state:
                self.win.config(bg="white")
                self.label.config(bg="white", fg="#d62d20")
            else:
                self.win.config(bg="#d62d20")
                self.label.config(bg="#d62d20", fg="white")
        elif self.flip_state:
            self.win.config(bg="white")
            self.label.config(bg="white", fg="black")
        else:
            self.win.config(bg="black")
            self.label.config(bg="black", fg="white")

        self.flip_state = not self.flip_state
        self.flip_job = self.win.after(700, self.flip_colors)


    def stop_flipping(self):
        if self.flip_job is not None:
            try:
                self.win.after_cancel(self.flip_job)
            except tk.TclError:
                pass
            self.flip_job = None


    def start_shaking(self):
        self.shake_x = 8
        self.shake_y = 3
        self.shake_colors()


    def shake_colors(self):
        if not hasattr(self, "shake_x"):
            return
        self.shake_x = -self.shake_x
        self.shake_y = -self.shake_y
        self._apply_position()
        self.shake_job = self.win.after(28, self.shake_colors)


    def stop_shaking(self):
        if self.shake_job is not None:
            try:
                self.win.after_cancel(self.shake_job)
            except tk.TclError:
                pass
            self.shake_job = None
        self.shake_x = 0
        self.shake_y = 0
        self._apply_position()


    def _apply_position(self):
        try:
            card_x = int(self.x + self.shake_x)
            card_y = int(self.y + self.shake_y)
            self.win.geometry(f"{BOX_W}x{BOX_H}+{card_x}+{card_y}")

            for padding, glow in zip((18, 12, 6), self.glow_windows):
                glow.geometry(
                    f"{BOX_W + padding * 2}x{BOX_H + padding * 2}+"
                    f"{int(card_x - padding)}+{int(card_y - padding)}"
                )
        except tk.TclError:
            pass


    def typewriter(self):
        if self._destroyed:
            return
        try:
            if self.typewriter_index <= len(self.full_text):
                self.label.config(text=self.full_text[:self.typewriter_index])
                self.typewriter_index += 1
                self.typewriter_job = self.win.after(70, self.typewriter)
        except tk.TclError:
            pass


    def rise(self, dy):
        self.y -= dy
        self._apply_position()


    def is_offscreen(self):
        expired = time.time() - self.spawn_time >= MAX_LIFE
        return expired or self.y + BOX_H < -50


    def destroy(self):
        if self._destroyed:
            return
        self._destroyed = True
        self.stop_flipping()
        self.stop_shaking()
        if self.typewriter_job is not None:
            try:
                self.win.after_cancel(self.typewriter_job)
            except tk.TclError:
                pass
            self.typewriter_job = None
        for glow in self.glow_windows:
            try:
                glow.destroy()
            except tk.TclError:
                pass
        try:
            self.win.destroy()
        except tk.TclError:
            pass


class LyricFloatApp:
    def __init__(self, root):
        self.root = root
        self.screen_w = root.winfo_screenwidth()
        self.screen_h = root.winfo_screenheight()
        self.next_lyric_idx = 0
        self.boxes = []
        self.last_frame_time = None
        self.current_side = "left"
        self.finished = False
        self._closing = False
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.start()

    def random_safe_x(self):
        center_x = self.screen_w // 2
        spacing = BOX_W + 60
        left_x = center_x - spacing
        right_x = center_x + 60

        if self.current_side == "left":
            self.current_side = "right"
            return left_x
        self.current_side = "left"
        return right_x

    def close_app(self):
        if getattr(self, "_closing", False):
            return
        self._closing = True
        self.finished = True

        for box in getattr(self, "boxes", []):
            box.destroy()

        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        try:
            pygame.mixer.quit()
        except Exception:
            pass

        try:
            self.root.destroy()
        except tk.TclError:
            pass

        os._exit(0)

    def start(self):
        if os.path.exists(SOUND_FILE):
            pygame.mixer.music.play()
        self.start_time = time.time()
        self.last_frame_time = self.start_time
        self.tick()

    def tick(self):
        now = time.time()
        elapsed = now - self.start_time
        dt = now - self.last_frame_time
        self.last_frame_time = now

        while (self.next_lyric_idx < len(LYRICS) and
               LYRICS[self.next_lyric_idx][0] <= elapsed):
            _, text = LYRICS[self.next_lyric_idx]
            x = self.random_safe_x()
            y = self.screen_h - BOX_H - BOTTOM_SPAWN_OFFSET

            box = LyricCard(self.root, text, x, y)
            self.boxes.append(box)
            self.next_lyric_idx += 1

        dy = RISE_SPEED * dt
        for box in self.boxes:
            box.rise(dy)

        still_visible = []
        for box in self.boxes:
            if box.is_offscreen():
                box.destroy()
            else:
                still_visible.append(box)
        self.boxes = still_visible


        final_cue = LYRICS[-1][0]
        audio_done = (os.path.exists(SOUND_FILE) and elapsed > 2.0
                      and not pygame.mixer.music.get_busy())
        if not self.finished and (audio_done or elapsed >= final_cue + END_HOLD):
            self.close_app()
            return

        if not self.finished:
            self.root.after(16, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    LyricFloatApp(root)
    root.mainloop()