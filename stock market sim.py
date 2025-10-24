import tkinter as tk
from tkinter import messagebox
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import random

# --- Root Window ---
root = tk.Tk()
root.title("Stock Simulation Betting Game")

# --- Globals ---
bet = {"balance": 1000}
frames = 1000
frame_interval = 20
ani = None

x_data, y_momentum_data, y_no_momentum_data = [], [], []

MAX_POINTS = 100  # limit points for performance

# --- Matplotlib Setup ---
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_title("Stock Price Simulation")
ax.set_xlabel("Time")
ax.set_ylabel("Price ($)")
ax.set_xlim(0, frames)
ax.set_ylim(0, 250)
ax.grid(True)

line_momentum, = ax.plot([], [], "g-", label="Momentum")
line_no_momentum, = ax.plot([], [], "r-", label="No Momentum")
ax.legend()

canvas = FigureCanvasTkAgg(fig, root)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# --- Betting Interface ---
bet_frame = tk.Frame(root, padx=10, pady=10)
bet_frame.pack()

tk.Label(bet_frame, text="Place your bet before the simulation starts:", font=("Arial", 12, "bold")).grid(row=0, columnspan=2)

tk.Label(bet_frame, text="Balance ($):").grid(row=1, column=0, sticky="w")
balance_var = tk.StringVar(value="1000")
tk.Entry(bet_frame, textvariable=balance_var, state="readonly", width=12).grid(row=1, column=1, sticky="w")

tk.Label(bet_frame, text="Bet Amount ($):").grid(row=2, column=0, sticky="w")
bet_entry = tk.Entry(bet_frame, width=12)
bet_entry.insert(0, "100")
bet_entry.grid(row=2, column=1, sticky="w")

tk.Label(bet_frame, text="Bet on:").grid(row=3, column=0, sticky="w")
bet_choice = tk.StringVar(value="momentum")
tk.Radiobutton(bet_frame, text="Momentum", variable=bet_choice, value="momentum").grid(row=3, column=1, sticky="w")
tk.Radiobutton(bet_frame, text="No Momentum", variable=bet_choice, value="no_momentum").grid(row=4, column=1, sticky="w")

result_label = tk.Label(bet_frame, text="", font=("Arial", 12), fg="blue")
result_label.grid(row=7, columnspan=2, pady=(10, 0))

# --- Price Generators ---
def get_rand_price_with_momentum():
    if not y_momentum_data:
        return 100
    last = y_momentum_data[-1]
    up = last > y_momentum_data[-2] if len(y_momentum_data) > 1 else random.choice([True, False])
    return last + (random.uniform(-1, 2) if up else random.uniform(-2, 1))

def get_rand_price_no_momentum():
    if not y_no_momentum_data:
        return 100
    last = y_no_momentum_data[-1]
    return last + random.uniform(-1.5, 1.5)

# --- Animation Functions ---
def init_func():
    line_momentum.set_data([], [])
    line_no_momentum.set_data([], [])
    return line_momentum, line_no_momentum

def animate(i):
    x_data.append(i)
    y_momentum_data.append(get_rand_price_with_momentum())
    y_no_momentum_data.append(get_rand_price_no_momentum())

    # Keep recent points only
    if len(x_data) > MAX_POINTS:
        x_data.pop(0)
        y_momentum_data.pop(0)
        y_no_momentum_data.pop(0)

    line_momentum.set_data(x_data, y_momentum_data)
    line_no_momentum.set_data(x_data, y_no_momentum_data)

    ax.set_xlim(x_data[0], x_data[-1])
    min_y = min(min(y_momentum_data), min(y_no_momentum_data)) - 5
    max_y = max(max(y_momentum_data), max(y_no_momentum_data)) + 5
    ax.set_ylim(min_y, max_y)

    if i == frames - 1:
        finish_simulation()

    return line_momentum, line_no_momentum

def start_simulation():
    global ani
    try:
        balance = float(balance_var.get())
        amount = float(bet_entry.get())
        if amount <= 0 or amount > balance:
            messagebox.showerror("Invalid Bet", "Bet must be positive and within your balance.")
            return
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter valid numbers.")
        return

    bet["balance"] = balance
    bet["amount"] = amount
    bet["choice"] = bet_choice.get()

    x_data.clear()
    y_momentum_data.clear()
    y_no_momentum_data.clear()
    result_label.config(text="")
    bet_frame.pack_forget()

    ani = FuncAnimation(fig, animate, frames=frames, init_func=init_func,
                        interval=frame_interval, blit=True, repeat=False)

def finish_simulation():
    if not y_momentum_data or not y_no_momentum_data:
        return

    momentum_end = y_momentum_data[-1]
    no_momentum_end = y_no_momentum_data[-1]

    winner = ("momentum" if momentum_end > no_momentum_end
              else "no_momentum" if no_momentum_end > momentum_end
              else "draw")

    balance = bet["balance"]
    amt = bet["amount"]

    if winner == bet["choice"]:
        balance += amt
        result = f"You WIN! +${amt:.2f}"
    elif winner == "draw":
        result = "It's a DRAW! Your bet is returned."
    else:
        balance -= amt
        result = f"You LOSE! -${amt:.2f}"

    balance_var.set(f"{balance:.2f}")
    result_label.config(text=f"Winner: {winner.replace('_', ' ').title()}\n{result}\nBalance: ${balance:.2f}")

    bet_frame.pack()

tk.Button(bet_frame, text="Start Simulation", command=start_simulation, bg="lightgreen").grid(row=6, columnspan=2, pady=(10, 0))

root.mainloop()