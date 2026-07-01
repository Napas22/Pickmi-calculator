import tkinter as tk
import math
import os
import random

try:
    from PIL import Image, ImageTk
    PIL_OK = True
except ImportError:
    PIL_OK = False

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BG_IMAGE   = os.path.join(SCRIPT_DIR, "background.jpg")

DISP_W = 292
DISP_H = 175

# ── Colour palette ───────────────────────────────────────────────────────────
DARK       = "#150015"
PINK_NUM   = "#d6537a"
PINK_OP    = "#b83868"
PURPLE_EQ  = "#7b2ff7"
PINK_FUNC  = "#c0407a"
FG         = "#ffffff"
EXPR_COL   = "#f0aacc"

STAR_CHARS  = ["✦", "✧", "★", "☆", "✩", "✪", "✫", "✬", "✭"]
STAR_COLORS = ["#ffffff", "#ffddee", "#ffaace", "#eeaaff", "#cc88ff",
               "#ff99dd", "#ffccee", "#ddaaff"]


class Calculator:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)

        self._input      = "0"
        self._stored     = 0.0
        self._operator   = None
        self._new_input  = True
        self._error      = False
        self._bg_photo   = None

        self._build_ui()

        # Dispatch built AFTER _build_ui so methods exist
        self._dispatch: dict = {
            **{d: self._digit for d in "0123456789"},
            ".":   self._dot,
            "+":   self._op,  "−": self._op, "×": self._op, "÷": self._op,
            "=":   self._equals,
            "⌫":   self._backspace,
            "C":   self._clear,
            "CE":  self._clear_entry,
            "+/−": self._negate,
            "%":   self._percent,
            "1/x": self._reciprocal,
            "x²":  self._square,
            "√x":  self._sqrt,
        }

        self._bind_keys()

    # ── UI ───────────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.configure(bg=DARK)
        self._build_display()
        self._build_buttons()

    def _build_display(self):
        self._canvas = tk.Canvas(
            self.root, width=DISP_W, height=DISP_H,
            bg="#0d000d", highlightthickness=0,
        )
        self._canvas.pack(fill="x", padx=4, pady=(4, 0))

        # 1 — background image (slightly darkened)
        if PIL_OK and os.path.exists(BG_IMAGE):
            from PIL import ImageEnhance
            img = Image.open(BG_IMAGE).resize((DISP_W, DISP_H), Image.LANCZOS)
            img = ImageEnhance.Brightness(img).enhance(0.55)
            self._bg_photo = ImageTk.PhotoImage(img)
            self._canvas.create_image(0, 0, anchor="nw", image=self._bg_photo)

        # 2 — stars around the border (fixed seed → same layout each launch)
        rng = random.Random(7)
        border = 32
        for _ in range(40):
            zone = rng.randint(0, 3)
            if zone == 0:   x, y = rng.randint(2, DISP_W - 2), rng.randint(2, border)
            elif zone == 1: x, y = rng.randint(2, DISP_W - 2), rng.randint(DISP_H - border, DISP_H - 2)
            elif zone == 2: x, y = rng.randint(2, border),      rng.randint(2, DISP_H - 2)
            else:           x, y = rng.randint(DISP_W - border, DISP_W - 2), rng.randint(2, DISP_H - 2)

            size  = rng.randint(8, 22)
            star  = rng.choice(STAR_CHARS)
            color = rng.choice(STAR_COLORS)
            self._canvas.create_text(x, y, text=star, fill=color,
                                     font=("Segoe UI", size))

        # 3 — expression line (on top)
        self._expr_id = self._canvas.create_text(
            DISP_W - 10, 20, anchor="e", text="",
            fill=EXPR_COL, font=("Segoe UI", 12),
        )

        # 4 — main number (on top); anchor="e" centres text vertically at y,
        #     so leave room for half the font height (~28px) above the bottom edge
        self._num_id = self._canvas.create_text(
            DISP_W - 10, DISP_H - 42, anchor="e", text="0",
            fill=FG, font=("Segoe UI Light", 42),
        )

    def _build_buttons(self):
        grid = tk.Frame(self.root, bg=DARK, padx=4, pady=4)
        grid.pack(fill="both", expand=True)

        layout = [
            [("%", PINK_FUNC), ("CE", PINK_FUNC), ("C",  PINK_FUNC), ("⌫",   PINK_FUNC)],
            [("1/x", PINK_FUNC), ("x²", PINK_FUNC), ("√x", PINK_FUNC), ("÷", PINK_OP)],
            [("7",   PINK_NUM),  ("8",  PINK_NUM),  ("9",  PINK_NUM),  ("×",  PINK_OP)],
            [("4",   PINK_NUM),  ("5",  PINK_NUM),  ("6",  PINK_NUM),  ("−",  PINK_OP)],
            [("1",   PINK_NUM),  ("2",  PINK_NUM),  ("3",  PINK_NUM),  ("+",  PINK_OP)],
            [("+/−", PINK_NUM),  ("0",  PINK_NUM),  (".",  PINK_NUM),  ("=",  PURPLE_EQ)],
        ]

        hover_cache: dict[str, str] = {}
        for r, row in enumerate(layout):
            for c, (text, color) in enumerate(row):
                hover = hover_cache.setdefault(color, self._lighter(color, 28))
                btn = tk.Button(
                    grid, text=text, bg=color, fg=FG,
                    font=("Segoe UI", 15), relief="flat", cursor="hand2",
                    activebackground=self._lighter(color, 50),
                    activeforeground=FG,
                    command=lambda t=text: self.press(t),
                )
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
                btn.bind("<Enter>", lambda _, b=btn, h=hover:  b.config(bg=h))
                btn.bind("<Leave>", lambda _, b=btn, clr=color: b.config(bg=clr))
            grid.rowconfigure(r, weight=1, minsize=58)
        for c in range(4):
            grid.columnconfigure(c, weight=1, minsize=68)

    # ── Keyboard ─────────────────────────────────────────────────────────────

    def _bind_keys(self):
        self.root.bind("<Key>", self._on_key)

    def _on_key(self, event: tk.Event):
        char_map = {
            **{str(i): str(i) for i in range(10)},
            "+": "+", "-": "−", "*": "×", "/": "÷",
            ".": ".", ",": ".",
        }
        sym_map = {
            "Return": "=", "KP_Enter": "=",
            "BackSpace": "⌫", "Escape": "C", "Delete": "CE",
        }
        if event.char in char_map:
            self.press(char_map[event.char])
        elif event.keysym in sym_map:
            self.press(sym_map[event.keysym])

    # ── Dispatch ──────────────────────────────────────────────────────────────

    def press(self, key: str):
        if self._error and key not in ("C", "CE"):
            return
        handler = self._dispatch.get(key)
        if handler:
            handler(key)

    # ── Operations ────────────────────────────────────────────────────────────

    def _digit(self, d: str):
        if self._new_input:
            self._input, self._new_input = d, False
        elif self._input == "0":
            self._input = d
        elif len(self._input.lstrip("-").replace(".", "")) < 15:
            self._input += d
        self._refresh()

    def _dot(self, _: str = ""):
        if self._new_input:
            self._input, self._new_input = "0.", False
        elif "." not in self._input:
            self._input += "."
        self._refresh()

    def _op(self, op: str):
        if not self._new_input and self._operator is not None:
            self._compute()
        self._stored   = self._to_float()
        self._operator = op
        self._new_input = True
        self._set_expr(f"{self._fmt(self._stored)} {op}")

    def _equals(self, _: str = ""):
        if self._operator is None:
            return
        a, b = self._stored, self._to_float()
        self._set_expr(f"{self._fmt(a)} {self._operator} {self._fmt(b)} =")
        result = self._apply(a, b, self._operator)
        if result is None:
            self._show_err("Деление на ноль")
            return
        self._operator, self._stored, self._new_input = None, 0.0, True
        self._show(result)

    def _backspace(self, _: str = ""):
        if self._new_input:
            return
        self._input = self._input[:-1] or "0"
        if self._input == "-":
            self._input = "0"
        self._refresh()

    def _clear(self, _: str = ""):
        self._input, self._stored     = "0", 0.0
        self._operator, self._new_input = None, True
        self._error = False
        self._set_num("0", 42)
        self._set_expr("")

    def _clear_entry(self, _: str = ""):
        self._input, self._new_input, self._error = "0", True, False
        self._set_num("0", 42)

    def _negate(self, _: str = ""):
        self._show(-self._to_float())
        self._new_input = False

    def _percent(self, _: str = ""):
        val = self._to_float()
        result = (self._stored * val / 100) if self._operator in ("+", "−") else (val / 100)
        self._show(result)
        self._new_input = True

    def _reciprocal(self, _: str = ""):
        val = self._to_float()
        if val == 0:
            self._show_err("Нельзя делить на ноль")
            return
        self._set_expr(f"1/({self._fmt(val)})")
        self._show(1 / val)
        self._new_input = True

    def _square(self, _: str = ""):
        val = self._to_float()
        self._set_expr(f"sqr({self._fmt(val)})")
        self._show(val ** 2)
        self._new_input = True

    def _sqrt(self, _: str = ""):
        val = self._to_float()
        if val < 0:
            self._show_err("Неверный ввод")
            return
        self._set_expr(f"√({self._fmt(val)})")
        self._show(math.sqrt(val))
        self._new_input = True

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _compute(self):
        result = self._apply(self._stored, self._to_float(), self._operator)
        if result is None:
            self._show_err("Деление на ноль")
            return
        self._stored = result
        self._show(result)
        self._new_input = True

    @staticmethod
    def _apply(a: float, b: float, op: str):
        if op == "+":  return a + b
        if op == "−":  return a - b
        if op == "×":  return a * b
        if op == "÷":  return None if b == 0 else a / b
        return None

    def _to_float(self) -> float:
        try:
            return float(self._input)
        except ValueError:
            return 0.0

    @staticmethod
    def _fmt(val: float) -> str:
        if val == int(val) and abs(val) < 1e15:
            return str(int(val))
        return f"{val:.10g}"

    @staticmethod
    def _lighter(hex_color: str, amount: int = 35) -> str:
        r = min(255, int(hex_color[1:3], 16) + amount)
        g = min(255, int(hex_color[3:5], 16) + amount)
        b = min(255, int(hex_color[5:7], 16) + amount)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _show(self, val: float):
        s = self._fmt(val)
        self._input = s
        self._set_num(s, max(20, 42 - max(0, len(s) - 12) * 3))

    def _refresh(self):
        s = self._input
        self._set_num(s, max(20, 42 - max(0, len(s) - 12) * 3))

    def _set_num(self, text: str, size: int = 42):
        self._canvas.itemconfig(self._num_id, text=text,
                                font=("Segoe UI Light", size))

    def _set_expr(self, text: str):
        self._canvas.itemconfig(self._expr_id, text=text)

    def _show_err(self, msg: str):
        self._error = True
        self._input = "0"
        self._set_num(msg, 18)


def main():
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
