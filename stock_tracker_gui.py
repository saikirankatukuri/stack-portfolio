import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime
import csv
import json

class EnhancedStockPortfolioTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CodeAlpha Stock Portfolio Tracker")
        self.root.geometry("900x700")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(True, True)
        
        # Enhanced stock data with more stocks and real-time-like prices
        self.stock_data = {
            "AAPL": {"name": "Apple Inc.", "price": 180.50, "change": 2.34},
            "TSLA": {"name": "Tesla Inc.", "price": 250.75, "change": -1.23},
            "GOOGL": {"name": "Alphabet Inc.", "price": 2750.25, "change": 15.67},
            "MSFT": {"name": "Microsoft Corp.", "price": 380.40, "change": 5.89},
            "AMZN": {"name": "Amazon.com Inc.", "price": 3200.80, "change": -12.45},
            "META": {"name": "Meta Platforms", "price": 485.60, "change": 8.92},
            "NVDA": {"name": "NVIDIA Corp.", "price": 450.30, "change": 25.67},
            "NFLX": {"name": "Netflix Inc.", "price": 420.90, "change": -3.21},
            "AMD": {"name": "AMD Inc.", "price": 165.40, "change": 7.89},
            "INTC": {"name": "Intel Corp.", "price": 45.30, "change": -2.34}
        }
        
        self.portfolio = {}
        self.transactions = []
        
        self.setup_gui()
        
    def setup_gui(self):
        """Set up the enhanced GUI."""
        # Color scheme
        colors = {
            'bg': '#1e1e2e',
            'fg': '#cdd6f4',
            'accent': '#89b4fa',
            'success': '#a6e3a1',
            'warning': '#f9e2af',
            'error': '#f38ba8'
        }
        
        # Main container
        main_frame = tk.Frame(self.root, bg=colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = tk.Frame(main_frame, bg=colors['bg'])
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(
            header_frame,
            text="CodeAlpha Stock Portfolio Tracker",
            font=("Segoe UI", 20, "bold"),
            bg=colors['bg'],
            fg=colors['accent']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            header_frame,
            text="Real-time stock tracking and portfolio management",
            font=("Segoe UI", 12),
            bg=colors['bg'],
            fg=colors['fg']
        )
        subtitle_label.pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Portfolio tab
        portfolio_frame = tk.Frame(notebook, bg=colors['bg'])
        notebook.add(portfolio_frame, text="Portfolio")
        
        # Market tab
        market_frame = tk.Frame(notebook, bg=colors['bg'])
        notebook.add(market_frame, text="Market")
        
        # Transactions tab
        transactions_frame = tk.Frame(notebook, bg=colors['bg'])
        notebook.add(transactions_frame, text="Transactions")
        
        # Setup portfolio tab
        self.setup_portfolio_tab(portfolio_frame, colors)
        
        # Setup market tab
        self.setup_market_tab(market_frame, colors)
        
        # Setup transactions tab
        self.setup_transactions_tab(transactions_frame, colors)
        
    def setup_portfolio_tab(self, parent, colors):
        """Setup the portfolio management tab."""
        # Left panel - controls
        control_frame = tk.Frame(parent, bg=colors['bg'])
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Stock selection
        tk.Label(control_frame, text="Select Stock:", bg=colors['bg'], fg=colors['fg']).pack(pady=(0, 5))
        
        self.stock_var = tk.StringVar()
        stock_combo = ttk.Combobox(
            control_frame,
            textvariable=self.stock_var,
            values=list(self.stock_data.keys()),
            width=15,
            font=("Segoe UI", 10)
        )
        stock_combo.pack(pady=(0, 10))
        
        # Quantity entry
        tk.Label(control_frame, text="Quantity:", bg=colors['bg'], fg=colors['fg']).pack(pady=(0, 5))
        self.quantity_var = tk.StringVar()
        quantity_entry = tk.Entry(control_frame, textvariable=self.quantity_var, width=15, font=("Segoe UI", 10))
        quantity_entry.pack(pady=(0, 10))
        
        # Action buttons
        buy_btn = tk.Button(
            control_frame,
            text="Buy Stock",
            command=self.buy_stock,
            bg=colors['success'],
            fg='black',
            font=("Segoe UI", 10, "bold"),
            width=12
        )
        buy_btn.pack(pady=(0, 5))
        
        sell_btn = tk.Button(
            control_frame,
            text="Sell Stock",
            command=self.sell_stock,
            bg=colors['warning'],
            fg='black',
            font=("Segoe UI", 10, "bold"),
            width=12
        )
        sell_btn.pack(pady=(0, 5))
        
        # Portfolio summary
        summary_frame = tk.Frame(control_frame, bg=colors['bg'])
        summary_frame.pack(pady=(20, 0))
        
        self.total_label = tk.Label(
            summary_frame,
            text="Total Value: $0.00",
            bg=colors['bg'],
            fg=colors['success'],
            font=("Segoe UI", 12, "bold")
        )
        self.total_label.pack()
        
        # Right panel - portfolio display
        portfolio_display = tk.Frame(parent, bg=colors['bg'])
        portfolio_display.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Create treeview for portfolio
        columns = ('Symbol', 'Name', 'Quantity', 'Price', 'Value', 'Change', 'Change %')
        self.portfolio_tree = ttk.Treeview(portfolio_display, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.portfolio_tree.heading(col, text=col)
            self.portfolio_tree.column(col, width=100, anchor='center')
        
        self.portfolio_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(portfolio_display, orient=tk.VERTICAL, command=self.portfolio_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.portfolio_tree.configure(yscrollcommand=scrollbar.set)
        
    def setup_market_tab(self, parent, colors):
        """Setup the market overview tab."""
        # Market data display
        market_frame = tk.Frame(parent, bg=colors['bg'])
        market_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('Symbol', 'Name', 'Price', 'Change', 'Change %')
        self.market_tree = ttk.Treeview(market_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.market_tree.heading(col, text=col)
            self.market_tree.column(col, width=150, anchor='center')
        
        self.market_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(market_frame, orient=tk.VERTICAL, command=self.market_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.market_tree.configure(yscrollcommand=scrollbar.set)
        
        # Populate market data
        self.update_market_data()
        
    def setup_transactions_tab(self, parent, colors):
        """Setup the transactions history tab."""
        # Transactions display
        transactions_frame = tk.Frame(parent, bg=colors['bg'])
        transactions_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('Date', 'Time', 'Action', 'Symbol', 'Quantity', 'Price', 'Total')
        self.transactions_tree = ttk.Treeview(transactions_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.transactions_tree.heading(col, text=col)
            self.transactions_tree.column(col, width=120, anchor='center')
        
        self.transactions_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(transactions_frame, orient=tk.VERTICAL, command=self.transactions_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.transactions_tree.configure(yscrollcommand=scrollbar.set)
        
        # Export button
        export_btn = tk.Button(
            transactions_frame,
            text="Export to CSV",
            command=self.export_transactions,
            bg='#89b4fa',
            fg='black',
            font=("Segoe UI", 10, "bold")
        )
        export_btn.pack(pady=(10, 0))
        
    def update_market_data(self):
        """Update the market data display."""
        self.market_tree.delete(*self.market_tree.get_children())
        
        for symbol, data in self.stock_data.items():
            change_percent = (data['change'] / data['price']) * 100
            self.market_tree.insert('', 'end', values=(
                symbol,
                data['name'],
                f"${data['price']:.2f}",
                f"${data['change']:.2f}",
                f"{change_percent:.2f}%"
            ))
        
    def buy_stock(self):
        """Buy stock and add to portfolio."""
        symbol = self.stock_var.get()
        try:
            quantity = int(self.quantity_var.get())
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be positive!")
                return
            
            if symbol not in self.stock_data:
                messagebox.showerror("Error", "Invalid stock symbol!")
                return
            
            price = self.stock_data[symbol]['price']
            total_cost = quantity * price
            
            # Add to portfolio
            if symbol in self.portfolio:
                self.portfolio[symbol] += quantity
            else:
                self.portfolio[symbol] = quantity
            
            # Record transaction
            self.transactions.append({
                'date': datetime.datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.datetime.now().strftime('%H:%M:%S'),
                'action': 'BUY',
                'symbol': symbol,
                'quantity': quantity,
                'price': price,
                'total': total_cost
            })
            
            self.update_portfolio_display()
            self.update_transactions_display()
            self.quantity_var.set("")
            messagebox.showinfo("Success", f"Bought {quantity} shares of {symbol} for ${total_cost:.2f}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
    
    def sell_stock(self):
        """Sell stock from portfolio."""
        symbol = self.stock_var.get()
        try:
            quantity = int(self.quantity_var.get())
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be positive!")
                return
            
            if symbol not in self.portfolio:
                messagebox.showerror("Error", "You don't own this stock!")
                return
            
            if self.portfolio[symbol] < quantity:
                messagebox.showerror("Error", f"You only own {self.portfolio[symbol]} shares!")
                return
            
            price = self.stock_data[symbol]['price']
            total_value = quantity * price
            
            # Update portfolio
            self.portfolio[symbol] -= quantity
            if self.portfolio[symbol] == 0:
                del self.portfolio[symbol]
            
            # Record transaction
            self.transactions.append({
                'date': datetime.datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.datetime.now().strftime('%H:%M:%S'),
                'action': 'SELL',
                'symbol': symbol,
                'quantity': quantity,
                'price': price,
                'total': total_value
            })
            
            self.update_portfolio_display()
            self.update_transactions_display()
            self.quantity_var.set("")
            messagebox.showinfo("Success", f"Sold {quantity} shares of {symbol} for ${total_value:.2f}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
    
    def update_portfolio_display(self):
        """Update the portfolio display."""
        self.portfolio_tree.delete(*self.portfolio_tree.get_children())
        
        total_value = 0
        for symbol, quantity in self.portfolio.items():
            data = self.stock_data[symbol]
            value = quantity * data['price']
            change = data['change'] * quantity
            change_percent = (data['change'] / data['price']) * 100
            
            self.portfolio_tree.insert('', 'end', values=(
                symbol,
                data['name'],
                quantity,
                f"${data['price']:.2f}",
                f"${value:.2f}",
                f"${change:.2f}",
                f"{change_percent:.2f}%"
            ))
            total_value += value
        
        self.total_label.config(text=f"Total Value: ${total_value:.2f}")
    
    def update_transactions_display(self):
        """Update the transactions display."""
        self.transactions_tree.delete(*self.transactions_tree.get_children())
        
        for transaction in self.transactions:
            self.transactions_tree.insert('', 'end', values=(
                transaction['date'],
                transaction['time'],
                transaction['action'],
                transaction['symbol'],
                transaction['quantity'],
                f"${transaction['price']:.2f}",
                f"${transaction['total']:.2f}"
            ))
    
    def export_transactions(self):
        """Export transactions to CSV."""
        if not self.transactions:
            messagebox.showinfo("Export", "No transactions to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['Date', 'Time', 'Action', 'Symbol', 'Quantity', 'Price', 'Total'])
                    for transaction in self.transactions:
                        writer.writerow([
                            transaction['date'],
                            transaction['time'],
                            transaction['action'],
                            transaction['symbol'],
                            transaction['quantity'],
                            transaction['price'],
                            transaction['total']
                        ])
                messagebox.showinfo("Export", f"Transactions exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Could not export: {e}")
    
    def run(self):
        """Start the GUI application."""
        self.update_portfolio_display()
        self.root.mainloop()

def main():
    """Main function to run the enhanced stock tracker GUI."""
    tracker = EnhancedStockPortfolioTracker()
    tracker.run()

if __name__ == "__main__":
    main()
