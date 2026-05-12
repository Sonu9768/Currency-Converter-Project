import tkinter as tk
from tkinter import font as tkfont, messagebox
import urllib.request
import json
import threading

BG = "#0a0a1a"
CARD = "#141428"
ACCENT = "#f9c900"
FG = "#ffffff"
DIM = "#888"


CURRENCIES = [
    "USD","EUR","GBP","INR","JPY","CAD","AUD","CHF","CNY","SGD",
    "AED","SAR","HKD","MYR","NZD","ZAR","SEK","NOK","DKK","PKR"
]


class CurrencyConverter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Currency Converter")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.rates = {}
        self._build()
        self._load_rates()

    def _build(self):
        tk.Label(self, text="💱  Currency Converter", bg=BG, fg=FG,
                 font=tkfont.Font(family="Helvetica", size=20, weight="bold")).pack(pady=(24,4))
        self.status = tk.Label(self, text="Fetching live rates...", bg=BG, fg=ACCENT,
                               font=tkfont.Font(family="Helvetica", size=11))
        self.status.pack(pady=(0,14))

        card = tk.Frame(self, bg=CARD, padx=30, pady=24)
        card.pack(padx=30, pady=6)

        lf = tkfont.Font(family="Helvetica", size=11)
        ef = tkfont.Font(family="Courier", size=22, weight="bold")

        # Amount
        tk.Label(card, text="Amount", bg=CARD, fg=DIM, font=lf).grid(row=0, column=0, columnspan=2, sticky="w")
        self.amount_var = tk.StringVar(value="1")
        tk.Entry(card, textvariable=self.amount_var, width=20,
                 font=ef, bg="#1e1e40", fg=FG, insertbackground=FG,
                 relief="flat", justify="center").grid(row=1, column=0, columnspan=2, pady=(4,16), ipady=6)

        # From
        tk.Label(card, text="From", bg=CARD, fg=DIM, font=lf).grid(row=2, column=0, padx=10, sticky="w")
        self.from_var = tk.StringVar(value="USD")
        tk.OptionMenu(card, self.from_var, *CURRENCIES).grid(row=3, column=0, padx=10, pady=4, sticky="ew")
        self._style_menu(card, row=3, col=0)

        # Swap
        tk.Button(card, text="⇄", command=self._swap,
                  bg=ACCENT, fg="#111", relief="flat",
                  font=tkfont.Font(family="Helvetica", size=16, weight="bold"),
                  width=3, cursor="hand2").grid(row=3, column=1, padx=6)

        # To
        tk.Label(card, text="To", bg=CARD, fg=DIM, font=lf).grid(row=2, column=2, padx=10, sticky="w")
        self.to_var = tk.StringVar(value="INR")
        tk.OptionMenu(card, self.to_var, *CURRENCIES).grid(row=3, column=2, padx=10, pady=4, sticky="ew")

        # Convert button
        tk.Button(card, text="Convert", command=self._convert,
                  bg=ACCENT, fg="#111", relief="flat",
                  font=tkfont.Font(family="Helvetica", size=14, weight="bold"),
                  padx=30, pady=8, cursor="hand2").grid(row=4, column=0, columnspan=3, pady=16)

        # Result
        self.result_lbl = tk.Label(card, text="— —", bg=CARD, fg=ACCENT,
                                   font=tkfont.Font(family="Courier", size=30, weight="bold"))
        self.result_lbl.grid(row=5, column=0, columnspan=3)
        self.rate_lbl = tk.Label(card, text="", bg=CARD, fg=DIM, font=lf)
        self.rate_lbl.grid(row=6, column=0, columnspan=3, pady=(4,0))

    def _style_menu(self, parent, row, col):
        for child in parent.grid_slaves(row=row, column=col):
            child.config(bg=ACCENT, fg="#111", activebackground="#e0b200",
                         relief="flat", font=tkfont.Font(family="Helvetica", size=12, weight="bold"))

    def _swap(self):
        a, b = self.from_var.get(), self.to_var.get()
        self.from_var.set(b); self.to_var.set(a)

    def _load_rates(self):
        def fetch():
            try:
                url = "https://open.er-api.com/v6/latest/USD"
                with urllib.request.urlopen(url, timeout=10) as r:
                    data = json.loads(r.read())
                self.rates = data.get("rates", {})
                self.status.config(text=f"✅ Live rates loaded", fg="#22c55e")
            except:
                self.status.config(text="⚠ Offline — using fallback rates", fg="#f59e0b")
                self.rates = {
                    "USD":1,"EUR":0.92,"GBP":0.79,"INR":83.5,"JPY":149.8,
                    "CAD":1.36,"AUD":1.53,"CHF":0.9,"CNY":7.24,"SGD":1.34,
                    "AED":3.67,"SAR":3.75,"HKD":7.82,"MYR":4.7,"NZD":1.63,
                    "ZAR":18.6,"SEK":10.5,"NOK":10.6,"DKK":6.9,"PKR":278
                }
        threading.Thread(target=fetch, daemon=True).start()

    def _convert(self):
        try:
            amount = float(self.amount_var.get())
        except:
            messagebox.showerror("Error", "Enter a valid number")
            return
        frm = self.from_var.get()
        to  = self.to_var.get()
        if not self.rates:
            messagebox.showerror("Error", "Rates not loaded yet")
            return
        usd_amount = amount / self.rates.get(frm, 1)
        result = usd_amount * self.rates.get(to, 1)
        self.result_lbl.config(text=f"{result:,.4f} {to}")
        rate = self.rates.get(to, 1) / self.rates.get(frm, 1)
        self.rate_lbl.config(text=f"1 {frm} = {rate:.4f} {to}")


if __name__ == "__main__":
    CurrencyConverter().mainloop()
