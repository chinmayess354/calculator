"""Classic-style calculator (Tkinter) with black + light blue and white + light blue themes.

Run:  python calculator_gui.py
Keyboard: digits, + - * / . ( ) %, Enter or = to calculate, Backspace, Esc to clear.
"""
import ast
import operator
import tkinter as tk

THEMES = {
    "dark": dict(
        bg="#0b0b0f", display="#14151a", text="#e8f4ff", sub="#6b7a8c",
        num="#1c1d24", num_hover="#2a2c36", num_text="#e8f4ff",
        op="#7cc4f5", op_hover="#a5d8fb", op_text="#06121c",
        util="#2b3440", util_hover="#3a4655", util_text="#7cc4f5",
    ),
    "light": dict(
        bg="#f4f9fe", display="#ffffff", text="#0d2438", sub="#7b8da0",
        num="#ffffff", num_hover="#e3f1fc", num_text="#0d2438",
        op="#5ab0ea", op_hover="#7cc4f5", op_text="#ffffff",
        util="#d6eafa", util_hover="#c2e0f6", util_text="#1d6fa8",
    ),
}

LAYOUT = [
    ["AC", "(", ")", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "−"],
    ["1", "2", "3", "+"],
    ["±", "0", ".", "="],
    ["⌫", "%", "◐", ""],
]
OPS = {"÷", "×", "−", "+"}
UTIL = {"AC", "(", ")", "±", "⌫", "%", "◐"}

BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow}
UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def safe_eval(node):
    if isinstance(node, ast.Expression):
        return safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in BIN:
        return BIN[type(node.op)](safe_eval(node.left), safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
        return UNARY[type(node.op)](safe_eval(node.operand))
    raise ValueError("bad expression")


def fmt(value):
    if isinstance(value, float):
        value = round(value, 10)
        if value.is_integer():
            value = int(value)
    return str(value)


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)
        self.theme_name = "dark"
        self.expr = ""
        self.finished = False  # True right after "="
        self.buttons = []

        self.display = tk.Frame(self)
        self.display.grid(row=0, column=0, sticky="nsew")
        self.sub_label = tk.Label(self.display, anchor="e", font=("Helvetica", 13))
        self.sub_label.pack(fill="x", padx=18, pady=(18, 0))
        self.main_label = tk.Label(self.display, anchor="e", font=("Helvetica", 38))
        self.main_label.pack(fill="x", padx=18, pady=(0, 14))

        self.pad = tk.Frame(self)
        self.pad.grid(row=1, column=0, sticky="nsew")
        for r, row in enumerate(LAYOUT):
            self.pad.rowconfigure(r, weight=1, uniform="r")
            for c, key in enumerate(row):
                self.pad.columnconfigure(c, weight=1, uniform="c")
                if not key:
                    continue
                kind = "op" if key in OPS or key == "=" else "util" if key in UTIL else "num"
                lbl = tk.Label(self.pad, text=key, font=("Helvetica", 18), width=4, height=2, cursor="hand2")
                lbl.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                lbl.bind("<Button-1>", lambda e, k=key: self.press(k))
                lbl.bind("<Enter>", lambda e, w=lbl, kd=kind: w.config(bg=self.t[kd + "_hover"]))
                lbl.bind("<Leave>", lambda e, w=lbl, kd=kind: w.config(bg=self.t[kd]))
                self.buttons.append((lbl, kind))

        self.bind("<Key>", self.on_key)
        self.apply_theme()
        self.refresh()

    @property
    def t(self):
        return THEMES[self.theme_name]

    def apply_theme(self):
        t = self.t
        self.config(bg=t["bg"])
        self.pad.config(bg=t["bg"], padx=8, pady=8)
        self.display.config(bg=t["display"])
        self.sub_label.config(bg=t["display"], fg=t["sub"])
        self.main_label.config(bg=t["display"], fg=t["text"])
        for lbl, kind in self.buttons:
            fg = t["op_text"] if kind == "op" else t["util_text"] if kind == "util" else t["num_text"]
            lbl.config(bg=t[kind], fg=fg)

    def refresh(self):
        text = self.expr or "0"
        self.main_label.config(text=text, font=("Helvetica", 38 if len(text) <= 11 else 24))

    def calculate(self):
        try:
            cleaned = self.expr.replace("×", "*").replace("÷", "/").replace("−", "-").replace("%", "/100")
            result = fmt(safe_eval(ast.parse(cleaned, mode="eval")))
            self.sub_label.config(text=self.expr + " =")
            self.expr = result
            self.finished = True
        except ZeroDivisionError:
            self.sub_label.config(text="Cannot divide by zero")
            self.expr, self.finished = "", False
        except Exception:
            self.sub_label.config(text="Invalid expression")
            self.expr, self.finished = "", False

    def press(self, key):
        if key == "◐":
            self.theme_name = "light" if self.theme_name == "dark" else "dark"
            self.apply_theme()
            return
        if key == "AC":
            self.expr, self.finished = "", False
            self.sub_label.config(text="")
        elif key == "⌫":
            self.expr = self.expr[:-1]
            self.finished = False
        elif key == "=":
            if self.expr:
                self.calculate()
        elif key == "±":
            self.expr = self.expr[1:] if self.expr.startswith("−") else ("−" + self.expr if self.expr else "")
        else:
            if self.finished and key not in OPS and key != "%":
                self.expr = ""
                self.sub_label.config(text="")
            self.finished = False
            if key in OPS:
                if not self.expr and key != "−":
                    return
                if self.expr and self.expr[-1] in OPS:
                    self.expr = self.expr[:-1]
            self.expr += key
        self.refresh()

    def on_key(self, event):
        mapping = {"*": "×", "/": "÷", "-": "−", "+": "+", "(": "(", ")": ")", "%": "%", ".": "."}
        if event.char.isdigit():
            self.press(event.char)
        elif event.char in mapping:
            self.press(mapping[event.char])
        elif event.keysym in ("Return", "KP_Enter") or event.char == "=":
            self.press("=")
        elif event.keysym == "BackSpace":
            self.press("⌫")
        elif event.keysym == "Escape":
            self.press("AC")


if __name__ == "__main__":
    Calculator().mainloop()