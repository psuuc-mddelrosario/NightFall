import tkinter as tk
from tkinter import ttk, messagebox
import random

# ---------------- GAME STATE ----------------
MAX_HEALTH = 100
START_TIME = 60  # seconds

health = MAX_HEALTH
time_left = START_TIME
game_over = False
current_event = None
inventory = {"Lamp": False, "Coffee": True, "Flashlight": False, "Jacket": True, "Phone": True}

# ---------------- EVENTS ----------------
events = [
    {"text": "The lights flicker violently.", "actions":[
        {"text": "Fix breaker", "risk": lambda: 5 if inventory["Lamp"] else 15, "effect": lambda: inventory.update({"Lamp": True})},
        {"text": "Ignore it", "risk": lambda: 10},
        {"text": "Call security", "risk": lambda: 5}
    ]},
    {"text": "You hear footsteps approaching.", "actions":[
        {"text": "Check hallway", "risk": lambda: 5 if inventory["Flashlight"] else 15},
        {"text": "Hide under desk", "risk": lambda: 2},
        {"text": "Run outside", "risk": lambda: 10}
    ]},
    {"text": "You feel an overwhelming fatigue.", "actions":[
        {"text": "Drink coffee", "risk": lambda: 0, "effect": lambda: inventory.update({"Coffee": False})},
        {"text": "Push through", "risk": lambda: 10},
        {"text": "Sit and rest", "risk": lambda: -5}
    ]},
    {"text": "Your computer screen glitches.", "actions":[
        {"text": "Restart system", "risk": lambda: 2},
        {"text": "Hit keyboard", "risk": lambda: 10},
        {"text": "Turn on flashlight", "risk": lambda: 0, "effect": lambda: inventory.update({"Flashlight": True})}
    ]},
    {"text": "A cold draft brushes past you.", "actions":[
        {"text": "Close window", "risk": lambda: 0},
        {"text": "Ignore it", "risk": lambda: 5},
        {"text": "Put on jacket", "risk": lambda: 0}
    ]},
    {"text": "A strange message appears on your phone.", "actions":[
        {"text": "Read it", "risk": lambda: 5},
        {"text": "Ignore it", "risk": lambda: 2},
        {"text": "Delete it", "risk": lambda: 0}
    ]},
    {"text": "A distant scream echoes.", "actions":[
        {"text": "Investigate", "risk": lambda: 10 if not inventory["Flashlight"] else 5},
        {"text": "Stay put", "risk": lambda: 2},
        {"text": "Cover ears", "risk": lambda: 0}
    ]},
]

# ---------------- GAME LOGIC ----------------
def reset_game():
    global health, time_left, game_over, inventory
    health = MAX_HEALTH
    time_left = START_TIME
    game_over = False
    inventory = {"Lamp": False, "Coffee": True, "Flashlight": False, "Jacket": True, "Phone": True}
    status.set("")
    update_ui()
    next_event()
    countdown()

def update_ui():
    health_bar["value"] = health
    health_label.config(text=f"Health: {health}")
    time_label.config(text=f"Time Left: {time_left}s")

def next_event():
    global current_event
    current_event = random.choice(events)
    event_label.config(text=current_event["text"])

    for widget in buttons_frame.winfo_children():
        widget.destroy()

    for act in current_event["actions"]:
        btn = tk.Button(buttons_frame, text=act["text"], width=25,
                        command=lambda a=act: choose_action(a))
        btn.pack(pady=3)

def choose_action(action):
    global health
    if game_over:
        return

    risk = action["risk"]()
    health -= risk
    if health > MAX_HEALTH:
        health = MAX_HEALTH
    status.set(f"You chose '{action['text']}'. Lost {risk} health.")

    if "effect" in action:
        action["effect"]()

    update_ui()
    check_status()

def check_status():
    global health
    if health <= 0:
        game_over_popup("You didn’t survive the night...")
    else:
        next_event()

def game_over_popup(message):
    global game_over
    game_over = True
    choice = messagebox.askyesno("GAME OVER", f"{message}\n\nRestart?")
    if choice:
        reset_game()
    else:
        root.destroy()

def countdown():
    global time_left, health
    if game_over:
        return

    time_left -= 1
    # Passive health loss
    health -= 1
    update_ui()

    if health <= 0:
        game_over_popup("You didn’t survive the night...")
        return
    if time_left <= 0:
        game_over_popup("Morning comes. You survived!")
        return

    root.after(1000, countdown)

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Night Shift: Winnable Horror")
root.geometry("580x380")
root.resizable(False, False)

tk.Label(root, text="Night Shift: Winnable Horror", font=("Arial", 16, "bold")).pack(pady=5)

health_bar = ttk.Progressbar(root, length=380, maximum=MAX_HEALTH)
health_bar.pack()

health_label = tk.Label(root, text="")
health_label.pack()

time_label = tk.Label(root, text="")
time_label.pack(pady=5)

event_label = tk.Label(root, text="", wraplength=520, font=("Arial", 11), fg="darkred")
event_label.pack(pady=10)

status = tk.StringVar()
tk.Label(root, textvariable=status, fg="black").pack()

buttons_frame = tk.Frame(root)
buttons_frame.pack(pady=5)

# ---------------- START GAME ----------------
reset_game()
root.mainloop()