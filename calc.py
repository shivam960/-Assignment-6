import tkinter as tk
import math

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("360x480")
        self.minsize(320, 420)
        self.configure(bg="#0b0f14")
        
        self.expression = tk.StringVar(value="")
        self.history = []
        
        self.display = tk.Entry(self, textvariable=self.expression, font=("Inter", 28), 
                               bd=0, relief="flat", justify="right", bg="#0b0f14", 
                               fg="#e5e7eb", insertbackground="#e5e7eb")
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew", ipady=18, padx=12, pady=(12, 6))
        
        self.grid_rowconfigure(0, weight=0)
        for r in range(1, 7):
            self.grid_rowconfigure(r, weight=1, uniform="row")
        for c in range(4):
            self.grid_columnconfigure(c, weight=1, uniform="col")
        
        self._build_buttons()
        self.bind("<Key>", self._on_key)
        self.display.bind("<Control-z>", lambda e: self._undo())

    def _build_buttons(self):
        btn = self._btn
        btn(1,0,"CE", self.clear_entry)
        btn(1,1,"C",  self.clear_all)
        btn(1,2,"⌫",  self.backspace)
        btn(1,3,"÷",  lambda: self.add_op("÷"), accent=True)

        btn(2,0,"(",  lambda: self.add_op("("))
        btn(2,1,")",  lambda: self.add_op(")"))
        btn(2,2,"%",  self.percent)
        btn(2,3,"×",  lambda: self.add_op("×"), accent=True)

        btn(3,0,"7",  lambda: self.add_op("7"))
        btn(3,1,"8",  lambda: self.add_op("8"))
        btn(3,2,"9",  lambda: self.add_op("9"))
        btn(3,3,"−",  lambda: self.add_op("−"), accent=True)

        btn(4,0,"4",  lambda: self.add_op("4"))
        btn(4,1,"5",  lambda: self.add_op("5"))
        btn(4,2,"6",  lambda: self.add_op("6"))
        btn(4,3,"+",  lambda: self.add_op("+"), accent=True)

        btn(5,0,"1",  lambda: self.add_op("1"))
        btn(5,1,"2",  lambda: self.add_op("2"))
        btn(5,2,"3",  lambda: self.add_op("3"))
        btn(5,3,"=",  self.evaluate, accent=True, filled=True)

        btn(6,0,"±",  self.toggle_sign)
        btn(6,1,"0",  lambda: self.add_op("0"))
        btn(6,2,".",  lambda: self.add_op("."))
        
        sub = tk.Frame(self, bg="#0b0f14")
        sub.grid(row=6, column=3, sticky="nsew", padx=(6,12), pady=(6,12))
        for i in range(2):
            sub.grid_rowconfigure(i, weight=1, uniform="subr")
        sub.grid_columnconfigure(0, weight=1)
        self._mk(sub,0,0,"x²", self.square)
        self._mk(sub,1,0,"√",  self.sqrt)

    def _mk(self, parent, r, c, text, cmd):
        b = tk.Button(parent, text=text, command=cmd, font=("Inter",16), bd=0, 
                     relief="flat", bg="#111827", fg="#ffffff", 
                     activebackground="#4b5563", activeforeground="#ffffff")
        b.grid(row=r, column=c, sticky="nsew", padx=0, pady=0, ipady=8)

    def _btn(self, row, col, text, cmd, accent=False, filled=False):
        bg = "#1f2937" if filled else "#111827"
        fg = "#ffffff"
        ac = "#374151" if accent and not filled else bg
        btn = tk.Button(self, text=text, command=cmd, font=("Inter",18),
                       bd=0, relief="flat", fg=fg, bg=ac, 
                       activebackground="#4b5563", activeforeground=fg)
        btn.grid(row=row, column=col, sticky="nsew",
                padx=(12 if col==0 else 6, 12 if col==3 else 6),
                pady=(6, 12 if row==6 else 6), ipady=14)

    def add_op(self, s):
        current = self.expression.get()
        # Prevent multiple decimal points in same number
        if s == ".":
            i = len(current) - 1
            while i >= 0 and current[i].isdigit():
                i -= 1
            if i >= 0 and current[i] == ".":
                return
        # Prevent consecutive operators
        if s in "÷×−+" and current and current[-1] in "÷×−+":
            current = current[:-1]
        self.expression.set(current + s)

    def clear_entry(self):
        exp = self.expression.get()
        i = max(exp.rfind(op) for op in ["+","−","×","÷"])
        self.expression.set("" if i == -1 else exp[:i+1])

    def clear_all(self):
        self.expression.set("")

    def backspace(self):
        self.expression.set(self.expression.get()[:-1])

    def percent(self):
        exp = self.expression.get()
        if not exp:
            return
        num, i = "", len(exp)-1
        while i >= 0 and (exp[i].isdigit() or exp[i] == "."):
            num = exp[i] + num
            i -= 1
        if not num:
            return
        try:
            val = float(num) / 100.0
            self.expression.set(exp[:i+1] + str(val))
        except Exception:
            pass

    def toggle_sign(self):
        exp = self.expression.get()
        if not exp:
            return
        i = len(exp)-1
        while i >= 0 and (exp[i].isdigit() or exp[i] == "."):
            i -= 1
        head, tail = exp[:i+1], exp[i+1:]
        if not tail:
            return
        if head and head[-1] in "÷×−+(" and not tail.startswith("−"):
            self.expression.set(head + "−" + tail)
        elif tail.startswith("−") and len(tail) > 1:
            self.expression.set(head + tail[1:])
        else:
            self.expression.set(head + "−" + tail)

    def square(self):
        exp = self.expression.get()
        if exp:
            self.expression.set(f"({exp})**2")

    def sqrt(self):
        exp = self.expression.get()
        if exp:
            self.expression.set(f"sqrt({exp})")

    def _normalize(self, s):
        return s.replace("×","*").replace("÷","/").replace("−","-")

    def evaluate(self):
        exp = self.expression.get()
        if not exp:
            return
        self.history.append(exp)
        try:
            norm = self._normalize(exp)
            val = eval(norm, {"__builtins__": {}}, {"sqrt": math.sqrt, "pi": math.pi})
            if isinstance(val, float):
                if val.is_integer():
                    val = int(val)
                else:
                    val = round(val, 10)  # Prevent floating point artifacts
            self.expression.set(str(val))
        except ZeroDivisionError:
            self.expression.set("Cannot divide by 0")
        except Exception:
            self.expression.set("Error")

    def _undo(self):
        if self.history:
            self.expression.set(self.history.pop())

    def _on_key(self, e):
        k = e.keysym
        ch = e.char
        if k in ("Return","KP_Enter"):
            self.evaluate()
        elif k == "BackSpace":
            self.backspace()
        elif k == "Escape":
            self.clear_all()
        elif ch in "0123456789.+-*/()":
            m = ch.replace("*","×").replace("/","÷").replace("-","−")
            self.add_op(m)

if __name__ == "__main__":
    Calculator().mainloop()