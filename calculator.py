import ast
import math
import operator
import tkinter as tk
from tkinter import messagebox

# Безопасные операторы и функции для парсера
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

FUNCTIONS = {
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "fact": lambda x: math.factorial(int(x)),
    "abs": abs,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def safe_eval(expr: str):
    """Безопасно вычисляет математическое выражение через AST."""
    expr = expr.replace("^", "**").replace("√", "sqrt")

    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        elif isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError(f"Неизвестная константа: {node.id}")
        elif isinstance(node, ast.BinOp):
            op = OPERATORS.get(type(node.op))
            if not op:
                raise ValueError("Неподдерживаемая операция")
            return op(_eval(node.left), _eval(node.right))
        elif isinstance(node, ast.UnaryOp):
            op = OPERATORS.get(type(node.op))
            if not op:
                raise ValueError("Неподдерживаемый унарный оператор")
            return op(_eval(node.operand))
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS:
                args = [_eval(arg) for arg in node.args]
                return FUNCTIONS[node.func.id](*args)
            raise ValueError("Неизвестная функция")
        else:
            raise ValueError("Некорректное выражение")

    tree = ast.parse(expr, mode="eval")
    return _eval(tree.body)


class ProCalculator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Инженерный калькулятор")
        self.root.geometry("620x480")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.expression = ""
        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        # Левая панель: дисплей + кнопки
        left_frame = tk.Frame(self.root, bg="#1e1e2e")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.display_var = tk.StringVar()
        display = tk.Entry(
            left_frame,
            textvariable=self.display_var,
            font=("Consolas", 22, "bold"),
            bg="#11111b",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            bd=0,
            justify="right",
        )
        display.pack(fill=tk.X, ipady=15, pady=(0, 10))
        display.focus_set()

        # Сетка кнопок
        buttons = [
            ["C", "⌫", "(", ")", "^"],
            ["sin", "cos", "tan", "√", "fact"],
            ["7", "8", "9", "/", "log"],
            ["4", "5", "6", "*", "ln"],
            ["1", "2", "3", "-", "pi"],
            ["0", ".", "%", "+", "="],
        ]

        btn_frame = tk.Frame(left_frame, bg="#1e1e2e")
        btn_frame.pack(fill=tk.BOTH, expand=True)

        for r, row in enumerate(buttons):
            btn_frame.rowconfigure(r, weight=1)
            for c, char in enumerate(row):
                btn_frame.columnconfigure(c, weight=1)
                bg_color = "#313244"
                fg_color = "#cdd6f4"

                if char == "=":
                    bg_color = "#a6e3a1"
                    fg_color = "#11111b"
                elif char in ("C", "⌫"):
                    bg_color = "#f38ba8"
                    fg_color = "#11111b"
                elif char in ("sin", "cos", "tan", "√", "fact", "log", "ln", "pi", "^", "%"):
                    bg_color = "#45475a"
                    fg_color = "#89b4fa"

                btn = tk.Button(
                    btn_frame,
                    text=char,
                    font=("Segoe UI", 12, "bold"),
                    bg=bg_color,
                    fg=fg_color,
                    activebackground="#585b70",
                    activeforeground="#ffffff",
                    bd=0,
                    cursor="hand2",
                    command=lambda ch=char: self.on_button_click(ch),
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

        # Правая панель: история вычислений
        right_frame = tk.Frame(self.root, bg="#181825", width=200)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        right_frame.pack_propagate(False)

        tk.Label(
            right_frame,
            text="История",
            font=("Segoe UI", 12, "bold"),
            bg="#181825",
            fg="#a6adc8",
        ).pack(pady=(8, 4))

        self.history_list = tk.Listbox(
            right_frame,
            font=("Consolas", 10),
            bg="#11111b",
            fg="#bac2de",
            bd=0,
            selectbackground="#313244",
            highlightthickness=0,
        )
        self.history_list.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.history_list.bind("<Double-Button-1>", self._load_from_history)

    def _bind_keys(self):
        self.root.bind("<Return>", lambda _: self.calculate())
        self.root.bind("<Escape>", lambda _: self.clear())

    def on_button_click(self, char: str):
        current = self.display_var.get()
        if char == "C":
            self.clear()
        elif char == "⌫":
            self.display_var.set(current[:-1])
        elif char == "=":
            self.calculate()
        elif char in ("sin", "cos", "tan", "log", "ln", "fact"):
            self.display_var.set(current + f"{char}(")
        elif char == "√":
            self.display_var.set(current + "√(")
        else:
            self.display_var.set(current + char)

    def clear(self):
        self.display_var.set("")

    def calculate(self):
        expr = self.display_var.get().strip()
        if not expr:
            return
        try:
            result = safe_eval(expr)
            if isinstance(result, float):
                result = round(result, 10)
                if result.is_integer():
                    result = int(result)
            self.history_list.insert(0, f"{expr} = {result}")
            self.display_var.set(str(result))
        except ZeroDivisionError:
            messagebox.showerror("Ошибка", "Деление на ноль невозможно!")
        except Exception as err:
            messagebox.showerror("Ошибка", f"Некорректное выражение:\n{err}")

    def _load_from_history(self, _event):
        selection = self.history_list.curselection()
        if selection:
            item = self.history_list.get(selection[0])
            expr = item.split("=")[0].strip()
            self.display_var.set(expr)


if __name__ == "__main__":
    root = tk.Tk()
    app = ProCalculator(root)
    root.mainloop()
