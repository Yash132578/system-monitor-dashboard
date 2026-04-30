import psutil
import tkinter as tk
from tkinter import ttk
from datetime import datetime

running = True
interval = 2000

def update_data():
    if running:
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent

        cpu_bar["value"] = cpu
        mem_bar["value"] = mem
        disk_bar["value"] = disk

        cpu_label.config(text=f"CPU: {cpu}%")
        mem_label.config(text=f"Memory: {mem}%")
        disk_label.config(text=f"Disk: {disk}%")

        time_label.config(text=datetime.now().strftime("%H:%M:%S"))

        # Alerts
        if cpu > 80 or mem > 85 or disk > 90:
            status_label.config(text="⚠️ High Usage!", fg="red")
        else:
            status_label.config(text="✅ Normal", fg="green")

        # Top processes
        for row in tree.get_children():
            tree.delete(row)

        processes = []
        for p in psutil.process_iter(['pid','name','cpu_percent']):
            try:
                processes.append(p.info)
            except:
                pass

        processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:5]

        for p in processes:
            tree.insert("", "end", values=(p['pid'], p['name'], p['cpu_percent']))

    root.after(interval, update_data)

def start():
    global running
    running = True

def stop():
    global running
    running = False

def save_log():
    with open("system_log.txt", "a") as f:
        f.write(f"{datetime.now()} | CPU: {cpu_bar['value']} | MEM: {mem_bar['value']} | DISK: {disk_bar['value']}\n")

def clear_log():
    open("system_log.txt", "w").close()

def change_interval(val):
    global interval
    interval = int(val)

# UI
root = tk.Tk()
root.title("System Monitor PRO")
root.geometry("600x600")

title = tk.Label(root, text="System Monitoring Dashboard PRO", font=("Arial", 16, "bold"))
title.pack(pady=10)

time_label = tk.Label(root, text="", font=("Arial", 10))
time_label.pack()

# CPU
cpu_label = tk.Label(root, text="CPU", font=("Arial", 12))
cpu_label.pack()
cpu_bar = ttk.Progressbar(root, length=400, maximum=100)
cpu_bar.pack(pady=5)

# Memory
mem_label = tk.Label(root, text="Memory", font=("Arial", 12))
mem_label.pack()
mem_bar = ttk.Progressbar(root, length=400, maximum=100)
mem_bar.pack(pady=5)

# Disk
disk_label = tk.Label(root, text="Disk", font=("Arial", 12))
disk_label.pack()
disk_bar = ttk.Progressbar(root, length=400, maximum=100)
disk_bar.pack(pady=5)

status_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
status_label.pack(pady=10)

# Buttons
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Start", command=start).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Stop", command=stop).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Save Log", command=save_log).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Clear Log", command=clear_log).grid(row=0, column=3, padx=5)

# Interval dropdown
interval_menu = ttk.Combobox(root, values=[1000,2000,5000])
interval_menu.set(2000)
interval_menu.pack()
interval_menu.bind("<<ComboboxSelected>>", lambda e: change_interval(interval_menu.get()))

# Process Table
columns = ("PID","Name","CPU")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.pack(pady=10, fill="both", expand=True)

update_data()
root.mainloop()