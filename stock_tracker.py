# advanced_stock_portfolio_tracker.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle
import numpy as np
import datetime
import csv
import random
import threading
import time
from collections import defaultdict

class AdvancedStockPortfolioTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CodeAlpha Advanced Stock Portfolio Tracker")
        self.root.geometry("1200x800")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(True, True)

        # ---------- STOCK DATA ----------
        self.stock_data = {
            "AAPL": {"name": "Apple Inc.", "price": 180.50, "color": "#4ecdc4"},
            "TSLA": {"name": "Tesla Inc.", "price": 250.75, "color": "#ff6b6b"},
            "GOOGL": {"name": "Alphabet Inc.", "price": 2750.25, "color": "#54a0ff"},
            "MSFT": {"name": "Microsoft Corp.", "price": 380.40, "color": "#96ceb4"},
            "AMZN": {"name": "Amazon.com Inc.", "price": 3200.80, "color": "#feca57"},
            "META": {"name": "Meta Platforms", "price": 485.60, "color": "#ff9ff3"},
            "NVDA": {"name": "NVIDIA Corp.", "price": 450.30, "color": "#00d2d3"},
            "NFLX": {"name": "Netflix Inc.", "price": 420.90, "color": "#5f27cd"},
            "AMD":  {"name": "AMD Inc.", "price": 165.40, "color": "#10ac84"},
            "INTC": {"name": "Intel Corp.", "price": 45.30,  "color": "#ff9f43"},
        }

        # History will store list of dicts with keys: o,h,l,c,vol
        for sym, data in self.stock_data.items():
            self.stock_data[sym]["history"] = self._generate_initial_ohlcv(data["price"], 80)

        self.portfolio = {}         # symbol -> quantity
        self.transactions = []      # list of dicts
        self.price_alerts = defaultdict(list)  # symbol -> list of alert dicts
        self.is_running = True
        self.profit_data = {
            "realized": 0.0,    # Profit from closed positions
            "unrealized": 0.0,  # Paper profit from open positions
            "total": 0.0        # Sum of realized + unrealized
        }

        self._setup_gui()
        self._start_price_updates()

    # ---------- UTIL ----------
    def _generate_initial_ohlcv(self, base, n=80):
        arr = []
        price = base
        for _ in range(n):
            drift = random.uniform(-1.2, 1.2)
            o = price
            c = max(0.1, o + drift + random.uniform(-0.4, 0.4))
            h = max(o, c) + abs(random.uniform(0.2, 1.2))
            l = min(o, c) - abs(random.uniform(0.2, 1.2))
            vol = random.randint(1_000_000, 9_000_000)
            arr.append({"o": o, "h": h, "l": l, "c": c, "vol": vol})
            price = c
        return arr

    def _next_ohlcv_tick(self, last_c):
        o = last_c["c"]
        step = random.uniform(-1.6, 1.6)
        c = max(0.1, o + step + random.uniform(-0.5, 0.5))
        h = max(o, c) + abs(random.uniform(0.1, 1.0))
        l = min(o, c) - abs(random.uniform(0.1, 1.0))
        vol = random.randint(1_000_000, 12_000_000)
        return {"o": o, "h": h, "l": l, "c": c, "vol": vol}

    # ---------- GUI ----------
    def _setup_gui(self):
        colors = {
            'bg': '#1e1e2e',
            'panel': '#242438',
            'fg': '#cdd6f4',
            'accent': '#89b4fa',
            'success': '#a6e3a1',
            'error': '#f38ba8'
        }

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=colors['bg'])
        style.configure("TNotebook.Tab", background=colors['panel'], foreground=colors['fg'])
        style.map("TNotebook.Tab", background=[("selected", colors['bg'])])
        style.configure("Treeview", background=colors['panel'], fieldbackground=colors['panel'], foreground=colors['fg'])
        style.configure("TButton", background=colors['panel'], foreground=colors['fg'])

        main = tk.Frame(self.root, bg=colors['bg'])
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        header = tk.Frame(main, bg=colors['bg'])
        header.pack(fill=tk.X, pady=(0, 10))
        tk.Label(header, text="CodeAlpha Advanced Stock Portfolio Tracker",
                 font=("Segoe UI", 22, "bold"), bg=colors['bg'], fg=colors['accent']).pack()
        tk.Label(header, text="Real-time stocks • Candles with Targets • Auto Trading • Profit Tracking",
                 font=("Segoe UI", 12), bg=colors['bg'], fg=colors['fg']).pack()

        notebook = ttk.Notebook(main)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Tabs
        self.dashboard_frame = tk.Frame(notebook, bg=colors['bg'])
        self.portfolio_frame = tk.Frame(notebook, bg=colors['bg'])
        self.market_frame = tk.Frame(notebook, bg=colors['bg'])
        self.charts_frame = tk.Frame(notebook, bg=colors['bg'])

        notebook.add(self.dashboard_frame, text="📊 Dashboard")
        notebook.add(self.portfolio_frame, text="💼 Portfolio")
        notebook.add(self.market_frame, text="📈 Market")
        notebook.add(self.charts_frame, text="📉 Charts")

        self._setup_dashboard_tab(colors)
        self._setup_portfolio_tab(colors)
        self._setup_market_tab(colors)
        self._setup_charts_tab(colors)

    def _setup_dashboard_tab(self, colors):
        # Portfolio summary
        summary_frame = tk.Frame(self.dashboard_frame, bg=colors['panel'], padx=10, pady=10)
        summary_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(summary_frame, text="Portfolio Summary", font=("Segoe UI", 14, "bold"), 
                bg=colors['panel'], fg=colors['accent']).pack(anchor="w")
        
        # Profit labels
        self.realized_label = tk.Label(summary_frame, text="Realized Profit: $0.00", 
                                      font=("Segoe UI", 12), bg=colors['panel'], fg=colors['success'])
        self.realized_label.pack(anchor="w")
        
        self.unrealized_label = tk.Label(summary_frame, text="Unrealized Profit: $0.00", 
                                        font=("Segoe UI", 12), bg=colors['panel'], fg=colors['accent'])
        self.unrealized_label.pack(anchor="w")
        
        self.total_profit_label = tk.Label(summary_frame, text="Total Profit: $0.00", 
                                         font=("Segoe UI", 12, "bold"), bg=colors['panel'], fg=colors['success'])
        self.total_profit_label.pack(anchor="w")

        # Portfolio value label
        self.portfolio_total_label = tk.Label(self.dashboard_frame, text="Portfolio Total: $0.00",
                                            font=("Segoe UI", 16, "bold"), bg=colors['bg'], fg=colors['success'])
        self.portfolio_total_label.pack(pady=10)

        # Recent transactions
        trans_frame = tk.Frame(self.dashboard_frame, bg=colors['panel'], padx=10, pady=10)
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(trans_frame, text="Recent Transactions", font=("Segoe UI", 14, "bold"), 
                bg=colors['panel'], fg=colors['accent']).pack(anchor="w")
        
        cols = ("Date", "Time", "Action", "Symbol", "Qty", "Price", "Total", "Profit")
        self.trans_tree = ttk.Treeview(trans_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.trans_tree.heading(c, text=c)
            self.trans_tree.column(c, width=100 if c not in ("Date", "Time") else 80, anchor="center")
        self.trans_tree.pack(fill=tk.BOTH, expand=True)

    def _setup_portfolio_tab(self, colors):
        top = tk.Frame(self.portfolio_frame, bg=colors['bg'])
        top.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(top, text="Symbol:", bg=colors['bg'], fg=colors['fg']).grid(row=0, column=0, padx=5, pady=5)
        self.stock_var = tk.StringVar(value="AAPL")
        ttk.Combobox(top, textvariable=self.stock_var, values=list(self.stock_data.keys()), width=10)\
            .grid(row=0, column=1, padx=5, pady=5)

        tk.Label(top, text="Quantity:", bg=colors['bg'], fg=colors['fg']).grid(row=0, column=2, padx=5, pady=5)
        self.quantity_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.quantity_var, width=10).grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(top, text="Buy", command=self.buy_stock).grid(row=0, column=4, padx=5)
        ttk.Button(top, text="Sell", command=self.sell_stock).grid(row=0, column=5, padx=5)
        ttk.Button(top, text="Export CSV", command=self.export_data).grid(row=0, column=6, padx=5)

        cols = ("Symbol", "Name", "Qty", "Avg Price", "Current Price", "Value", "PnL", "PnL %")
        self.portfolio_tree = ttk.Treeview(self.portfolio_frame, columns=cols, show="headings", height=18)
        for c in cols:
            self.portfolio_tree.heading(c, text=c)
            self.portfolio_tree.column(c, width=120, anchor="center")
        self.portfolio_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _setup_market_tab(self, colors):
        cols = ("Symbol", "Name", "Price", "Change", "Change %", "Volume")
        self.stock_tree = ttk.Treeview(self.market_frame, columns=cols, show="headings", height=22)
        for c in cols:
            self.stock_tree.heading(c, text=c)
            self.stock_tree.column(c, width=140 if c != "Name" else 220, anchor="center")
        self.stock_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _setup_charts_tab(self, colors):
        # Controls
        controls = tk.Frame(self.charts_frame, bg=colors['bg'])
        controls.pack(fill=tk.X, padx=8, pady=6)

        tk.Label(controls, text="Symbol:", bg=colors['bg'], fg=colors['fg']).pack(side=tk.LEFT, padx=(0, 6))
        self.chart_symbol = tk.StringVar(value="AAPL")
        cb = ttk.Combobox(controls, textvariable=self.chart_symbol, values=list(self.stock_data.keys()), width=10)
        cb.pack(side=tk.LEFT)
        cb.bind("<<ComboboxSelected>>", lambda e: self._draw_chart())

        # Target price entry
        tk.Label(controls, text="Target Price:", bg=colors['bg'], fg=colors['fg']).pack(side=tk.LEFT, padx=(10, 5))
        self.target_price_var = tk.StringVar()
        ttk.Entry(controls, textvariable=self.target_price_var, width=8).pack(side=tk.LEFT)
        
        # Stop price entry
        tk.Label(controls, text="Stop Price:", bg=colors['bg'], fg=colors['fg']).pack(side=tk.LEFT, padx=(10, 5))
        self.stop_price_var = tk.StringVar()
        ttk.Entry(controls, textvariable=self.stop_price_var, width=8).pack(side=tk.LEFT)
        
        # Add alert button
        ttk.Button(controls, text="Add Alert", command=self.add_price_alert).pack(side=tk.LEFT, padx=5)
        
        # Refresh button
        ttk.Button(controls, text="Refresh", command=self._draw_chart).pack(side=tk.LEFT, padx=6)
        
        # Clear alerts button
        ttk.Button(controls, text="Clear Alerts", command=self.clear_alerts).pack(side=tk.LEFT, padx=5)

        # Figure (candles + volume)
        self.fig = plt.Figure(figsize=(10, 6), facecolor=colors['bg'])
        self.ax_price = self.fig.add_axes([0.07, 0.28, 0.90, 0.67])   # left, bottom, width, height
        self.ax_vol = self.fig.add_axes([0.07, 0.08, 0.90, 0.15], sharex=self.ax_price)

        for ax in (self.ax_price, self.ax_vol):
            ax.set_facecolor(colors['bg'])
            ax.tick_params(colors='#cdd6f4')
            ax.grid(True, alpha=0.15)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.charts_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        # Connect click event for adding alerts
        self.canvas.mpl_connect('button_press_event', self.on_chart_click)

        self._draw_chart()

    # ---------- CHART INTERACTION ----------
    def on_chart_click(self, event):
        if event.inaxes != self.ax_price:
            return
            
        sym = self.chart_symbol.get()
        current_price = self.stock_data[sym]["history"][-1]["c"]
        clicked_price = event.ydata
        
        # Set the price in the appropriate field based on whether it's above/below current
        if clicked_price > current_price:
            self.target_price_var.set(f"{clicked_price:.2f}")
        else:
            self.stop_price_var.set(f"{clicked_price:.2f}")

    def add_price_alert(self):
        sym = self.chart_symbol.get()
        try:
            target_price = float(self.target_price_var.get()) if self.target_price_var.get() else None
            stop_price = float(self.stop_price_var.get()) if self.stop_price_var.get() else None
        except ValueError:
            messagebox.showerror("Error", "Please enter valid prices!")
            return
            
        if not target_price and not stop_price:
            messagebox.showerror("Error", "Please enter at least one price!")
            return
            
        current_price = self.stock_data[sym]["history"][-1]["c"]
        
        if target_price:
            alert = {
                "price": target_price,
                "type": "target",
                "active": True,
                "triggered": False
            }
            self.price_alerts[sym].append(alert)
            
        if stop_price:
            alert = {
                "price": stop_price,
                "type": "stop",
                "active": True,
                "triggered": False
            }
            self.price_alerts[sym].append(alert)
            
        messagebox.showinfo("Success", f"Price alerts added for {sym}")
        self._draw_chart()

    def clear_alerts(self):
        sym = self.chart_symbol.get()
        if sym in self.price_alerts:
            del self.price_alerts[sym]
            messagebox.showinfo("Success", f"Alerts cleared for {sym}")
            self._draw_chart()

    # ---------- CHART RENDER ----------
    def _draw_chart(self):
        sym = self.chart_symbol.get()
        data = self.stock_data[sym]["history"]

        self.ax_price.clear()
        self.ax_vol.clear()
        # Re-apply face & grid after clear
        for ax in (self.ax_price, self.ax_vol):
            ax.set_facecolor('#1e1e2e')
            ax.tick_params(colors='#cdd6f4')
            ax.grid(True, alpha=0.15)

        n = len(data)
        x = np.arange(n)

        # Candlesticks
        candle_up = "#26de81"    # green
        candle_down = "#fc5c65"  # red
        width = 0.6

        for i, bar in enumerate(data):
            o, h, l, c = bar["o"], bar["h"], bar["l"], bar["c"]
            color = candle_up if c >= o else candle_down
            # wick
            self.ax_price.vlines(i, l, h, linewidth=1.2, color=color, alpha=0.9)
            # body
            rect = Rectangle((i - width/2, min(o, c)), width, abs(c - o),
                             facecolor=color, edgecolor=color, alpha=0.9)
            self.ax_price.add_patch(rect)

        closes = np.array([b["c"] for b in data])
        # Moving averages
        def sma(arr, w):
            if len(arr) < w:
                return np.array([])
            out = np.convolve(arr, np.ones(w)/w, mode='valid')
            pad = np.array([np.nan]*(w-1))
            return np.concatenate([pad, out])

        ma_short = sma(closes, 10)
        ma_long = sma(closes, 20)

        self.ax_price.plot(x, ma_short, linewidth=2, label="MA 10", color="#00d2d3")
        self.ax_price.plot(x, ma_long, linewidth=2, label="MA 20", color="#feca57")

        # Draw price alerts
        current_price = data[-1]["c"]
        for alert in self.price_alerts.get(sym, []):
            if alert["active"] and not alert["triggered"]:
                color = "#a6e3a1" if alert["type"] == "target" else "#f38ba8"
                self.ax_price.axhline(alert["price"], color=color, linestyle="--", alpha=0.7)
                self.ax_price.text(n-5, alert["price"], 
                                 f"{alert['type'].title()} {alert['price']:.2f}",
                                 color=color, va='center', ha='right', backgroundcolor="#1e1e2e")

        self.ax_price.set_title(f"{sym} — Candles with MAs & Alerts", color="#cdd6f4", fontsize=13, fontweight="bold")
        self.ax_price.set_ylabel("Price ($)", color="#cdd6f4")
        self.ax_price.legend(facecolor="#242438", edgecolor="#242438", labelcolor="#cdd6f4")

        # Volume bars
        vols = np.array([b["vol"] for b in data])
        colors = [candle_up if data[i]["c"] >= data[i]["o"] else candle_down for i in range(n)]
        self.ax_vol.bar(x, vols, width=0.8, alpha=0.8, color=colors)
        self.ax_vol.set_ylabel("Vol", color="#cdd6f4")

        self.fig.tight_layout()
        self.canvas.draw_idle()

    # ---------- LIVE UPDATES ----------
    def _start_price_updates(self):
        def updater():
            while self.is_running:
                for sym, d in self.stock_data.items():
                    hist = d["history"]
                    nxt = self._next_ohlcv_tick(hist[-1])
                    d["price"] = nxt["c"]
                    hist.append(nxt)
                    if len(hist) > 120:
                        del hist[0]  # keep window manageable
                
                # Check price alerts
                self.check_price_alerts()
                
                self.root.after(0, self._update_everything)
                time.sleep(1)
        threading.Thread(target=updater, daemon=True).start()

    def check_price_alerts(self):
        for sym, alerts in self.price_alerts.items():
            current_price = self.stock_data[sym]["history"][-1]["c"]
            
            for alert in alerts:
                if alert["active"] and not alert["triggered"]:
                    if alert["type"] == "target" and current_price >= alert["price"]:
                        alert["triggered"] = True
                        self.execute_alert(sym, alert, current_price)
                    elif alert["type"] == "stop" and current_price <= alert["price"]:
                        alert["triggered"] = True
                        self.execute_alert(sym, alert, current_price)

    def execute_alert(self, symbol, alert, current_price):
        if symbol not in self.portfolio or self.portfolio[symbol] == 0:
            return
            
        qty = self.portfolio[symbol]
        self.portfolio[symbol] = 0
        
        # Record the sale
        self.transactions.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "action": "SELL",
            "symbol": symbol,
            "quantity": qty,
            "price": current_price,
            "total": current_price * qty,
            "alert": alert["type"]
        })
        
        # Calculate profit
        avg_price = self._calc_avg_price(symbol)
        if avg_price:
            profit = (current_price - avg_price) * qty
            self.profit_data["realized"] += profit
            self.profit_data["total"] = self.profit_data["realized"] + self.profit_data["unrealized"]
            
        messagebox.showinfo("Alert Triggered", 
                          f"{symbol} {alert['type']} at {alert['price']:.2f} triggered!\n"
                          f"Sold {qty} shares at {current_price:.2f}")

    def _update_everything(self):
        self._update_stock_display()
        self._update_portfolio_display()
        self._update_profit_display()
        self._update_transaction_display()
        self._draw_chart()

    # ---------- TABLE & PORTFOLIO ----------
    def _update_stock_display(self):
        self.stock_tree.delete(*self.stock_tree.get_children())
        for sym, d in self.stock_data.items():
            hist = d["history"]
            price = hist[-1]["c"]
            prev = hist[-2]["c"] if len(hist) > 1 else price
            chg = price - prev
            chg_pct = (chg / prev) * 100 if prev != 0 else 0.0
            vol = hist[-1]["vol"]
            self.stock_tree.insert("", "end", values=(
                sym, d["name"], f"${price:.2f}", f"${chg:.2f}", f"{chg_pct:.2f}%", f"{vol:,}"
            ))

    def _update_portfolio_display(self):
        self.portfolio_tree.delete(*self.portfolio_tree.get_children())
        total_value = 0.0
        unrealized_profit = 0.0

        for sym, qty in self.portfolio.items():
            price = self.stock_data[sym]["history"][-1]["c"]
            avg_price = self._calc_avg_price(sym) or price
            value = qty * price
            pnl = (price - avg_price) * qty
            pnl_pct = ((price - avg_price) / avg_price * 100) if avg_price else 0.0

            total_value += value
            unrealized_profit += pnl

            self.portfolio_tree.insert("", "end", values=(
                sym, self.stock_data[sym]["name"], qty,
                f"${avg_price:.2f}", f"${price:.2f}",
                f"${value:.2f}", f"${pnl:.2f}", f"{pnl_pct:.2f}%"
            ))

        # Update unrealized profit
        self.profit_data["unrealized"] = unrealized_profit
        self.profit_data["total"] = self.profit_data["realized"] + self.profit_data["unrealized"]

        self.portfolio_total_label.config(text=f"Portfolio Total: ${total_value:.2f}")

    def _update_profit_display(self):
        self.realized_label.config(text=f"Realized Profit: ${self.profit_data['realized']:.2f}")
        self.unrealized_label.config(text=f"Unrealized Profit: ${self.profit_data['unrealized']:.2f}")
        self.total_profit_label.config(text=f"Total Profit: ${self.profit_data['total']:.2f}")

    def _update_transaction_display(self):
        self.trans_tree.delete(*self.trans_tree.get_children())
        # Show last 10 transactions
        for t in self.transactions[-10:][::-1]:
            profit = ""
            if "alert" in t:
                action = f"{t['action']} ({t['alert']})"
            else:
                action = t["action"]
                
            if t["action"] == "SELL":
                avg_price = self._calc_avg_price(t["symbol"], before_transaction=True)
                if avg_price:
                    profit = f"${(t['price'] - avg_price) * t['quantity']:.2f}"
            
            self.trans_tree.insert("", "end", values=(
                t["date"], t["time"], action, t["symbol"], t["quantity"],
                f"${t['price']:.2f}", f"${t['total']:.2f}", profit
            ))

    def _calc_avg_price(self, symbol, before_transaction=False):
        buys = []
        qty = 0
        spent = 0.0
        
        for t in self.transactions:
            if t["symbol"] == symbol:
                if t["action"] == "BUY":
                    buys.append(t)
                    qty += t["quantity"]
                    spent += t["price"] * t["quantity"]
                elif t["action"] == "SELL":
                    if before_transaction and t == self.transactions[-1]:
                        continue  # Skip the most recent sell if calculating before it
                    qty -= t["quantity"]
                    # Reduce spent proportionally
                    if qty <= 0:
                        spent = 0
                    else:
                        spent = spent * (qty / (qty + t["quantity"]))
        
        if qty == 0:
            return None
        return spent / qty

    def buy_stock(self):
        symbol = self.stock_var.get().strip().upper()
        if symbol not in self.stock_data:
            messagebox.showerror("Error", "Invalid stock symbol!")
            return
        try:
            quantity = int(self.quantity_var.get())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive quantity!")
            return

        price = self.stock_data[symbol]["history"][-1]["c"]
        total_cost = price * quantity
        self.portfolio[symbol] = self.portfolio.get(symbol, 0) + quantity
        self.transactions.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "action": "BUY",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "total": total_cost
        })
        self.quantity_var.set("")
        self._update_portfolio_display()
        messagebox.showinfo("Success", f"Bought {quantity} shares of {symbol} for ${total_cost:.2f}")

    def sell_stock(self):
        symbol = self.stock_var.get().strip().upper()
        if symbol not in self.portfolio:
            messagebox.showerror("Error", "You don't own this stock!")
            return
        try:
            quantity = int(self.quantity_var.get())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive quantity!")
            return

        if self.portfolio[symbol] < quantity:
            messagebox.showerror("Error", f"You only own {self.portfolio[symbol]} shares!")
            return

        price = self.stock_data[symbol]["history"][-1]["c"]
        total_value = price * quantity
        self.portfolio[symbol] -= quantity
        if self.portfolio[symbol] == 0:
            del self.portfolio[symbol]

        # Calculate profit
        avg_price = self._calc_avg_price(symbol)
        if avg_price:
            profit = (price - avg_price) * quantity
            self.profit_data["realized"] += profit
            self.profit_data["total"] = self.profit_data["realized"] + self.profit_data["unrealized"]

        self.transactions.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "total": total_value
        })
        self.quantity_var.set("")
        self._update_portfolio_display()
        self._update_profit_display()
        messagebox.showinfo("Success", f"Sold {quantity} shares of {symbol} for ${total_value:.2f}")

    def export_data(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            with open(filename, "w", newline="") as f:
                writer = csv.writer(f)
                # Write portfolio summary
                writer.writerow(["Portfolio Summary"])
                writer.writerow(["Symbol", "Name", "Quantity", "Avg Price", "Current Price", "Value", "PnL"])
                for sym, qty in self.portfolio.items():
                    price = self.stock_data[sym]["history"][-1]["c"]
                    avg_price = self._calc_avg_price(sym) or price
                    value = qty * price
                    pnl = (price - avg_price) * qty
                    writer.writerow([
                        sym, self.stock_data[sym]["name"], qty, 
                        f"{avg_price:.2f}", f"{price:.2f}", 
                        f"{value:.2f}", f"{pnl:.2f}"
                    ])
                
                # Write profit summary
                writer.writerow([])
                writer.writerow(["Profit Summary"])
                writer.writerow(["Realized Profit", f"${self.profit_data['realized']:.2f}"])
                writer.writerow(["Unrealized Profit", f"${self.profit_data['unrealized']:.2f}"])
                writer.writerow(["Total Profit", f"${self.profit_data['total']:.2f}"])
                
                # Write transactions
                writer.writerow([])
                writer.writerow(["Transaction History"])
                writer.writerow(["Date", "Time", "Action", "Symbol", "Quantity", "Price", "Total", "Profit"])
                for t in self.transactions:
                    profit = ""
                    if t["action"] == "SELL":
                        avg_price = self._calc_avg_price(t["symbol"], before_transaction=True)
                        if avg_price:
                            profit = f"{(t['price'] - avg_price) * t['quantity']:.2f}"
                    writer.writerow([
                        t["date"], t["time"], t["action"], t["symbol"],
                        t["quantity"], f"{t['price']:.2f}", f"{t['total']:.2f}", profit
                    ])
                    
            messagebox.showinfo("Export", f"Portfolio exported to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Could not export: {e}")

    # ---------- RUN ----------
    def run(self):
        self._update_everything()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self.is_running = False
        self.root.destroy()

def main():
    app = AdvancedStockPortfolioTracker()
    app.run()

if __name__ == "__main__":
    main()