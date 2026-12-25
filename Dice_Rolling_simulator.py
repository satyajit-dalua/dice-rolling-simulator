import tkinter as tk
import random
import os

try:
    import winsound
except ImportError:
    winsound = None

# ---------------- Theme & Constants ----------------
BG = "#eef2f7"
CARD_BG = "#ffffff"
CARD_BORDER = "#cbd5e1"
HEADER_BG = "#1e293b"
TEXT_DARK = "#0f172a"
TEXT_MUTED = "#64748b"

P1_COLOR = "#dc2626"
P1_LIGHT = "#fee2e2"
P2_COLOR = "#2563eb"
P2_LIGHT = "#dbeafe"

FONT_FAMILY = "Segoe UI"

BOARD = 35
ROWS = 5
COLS = 7
BOARD_W = 490
BOARD_H = 350
SIZE = BOARD_W // COLS

# ---------------- Game State ----------------
player_pos = [-1, -1]
history = [[], []]
attempts = [0, 0]
player_names = ["Player 1", "Player 2"]
current_player = 0
game_over = False
is_rolling = False
confetti_after_id = None
confetti_items = []
roll_after_id = None

# ---------------- Window ----------------
root = tk.Tk()
root.title("🎲 Dice Rolling Simulator")
root.geometry("900x680")
root.configure(bg=BG)
root.resizable(False, False)

# ---------------- Sound Helper ----------------
SOUND_FILE = os.path.join(os.path.dirname(__file__), "click.wav")


def click_sound():
    if winsound is None:
        return
    try:
        winsound.PlaySound(
            SOUND_FILE,
            winsound.SND_FILENAME | winsound.SND_ASYNC
        )
    except (RuntimeError, OSError):
        pass


# ---------------- Hover Helper ----------------
def add_hover(btn, normal_bg, hover_bg):
    def on_enter(_event):
        if str(btn["state"]) != "disabled":
            btn.config(bg=hover_bg)

    def on_leave(_event):
        if str(btn["state"]) != "disabled":
            btn.config(bg=normal_bg)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)


# ---------------- Rounded Rectangle Helper ----------------
def round_rect(canvas_widget, x1, y1, x2, y2, r=16, **kwargs):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas_widget.create_polygon(points, smooth=True, **kwargs)


# ---------------- Header Bar ----------------
header = tk.Frame(root, bg=HEADER_BG, height=56)
header.pack(side="top", fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="🎲  Dice Rolling Simulator",
    bg=HEADER_BG,
    fg="#f8fafc",
    font=(FONT_FAMILY, 16, "bold")
).pack(side="left", padx=22)

tk.Label(
    header,
    text="Two-Player Board Game",
    bg=HEADER_BG,
    fg="#94a3b8",
    font=(FONT_FAMILY, 10)
).pack(side="right", padx=22)

# ---------------- Player Names Card ----------------
name_card = tk.Frame(
    root,
    bg=CARD_BG,
    highlightbackground=CARD_BORDER,
    highlightthickness=1
)
name_card.place(x=20, y=70, width=860, height=56)

tk.Label(
    name_card,
    text="●",
    bg=CARD_BG,
    fg=P1_COLOR,
    font=(FONT_FAMILY, 13, "bold")
).place(x=18, y=14)

tk.Label(
    name_card,
    text="Player 1:",
    bg=CARD_BG,
    fg=TEXT_DARK,
    font=(FONT_FAMILY, 10, "bold")
).place(x=38, y=17)

name1_entry = tk.Entry(
    name_card,
    font=(FONT_FAMILY, 10),
    bg="#f8fafc",
    fg=TEXT_DARK,
    relief="solid",
    bd=1,
    width=20
)
name1_entry.place(x=108, y=16, height=26)
name1_entry.insert(0, "Player 1")

tk.Label(
    name_card,
    text="●",
    bg=CARD_BG,
    fg=P2_COLOR,
    font=(FONT_FAMILY, 13, "bold")
).place(x=320, y=14)

tk.Label(
    name_card,
    text="Player 2:",
    bg=CARD_BG,
    fg=TEXT_DARK,
    font=(FONT_FAMILY, 10, "bold")
).place(x=340, y=17)

name2_entry = tk.Entry(
    name_card,
    font=(FONT_FAMILY, 10),
    bg="#f8fafc",
    fg=TEXT_DARK,
    relief="solid",
    bd=1,
    width=20
)
name2_entry.place(x=410, y=16, height=26)
name2_entry.insert(0, "Player 2")


def save_names(_event=None):
    click_sound()
    player_names[0] = name1_entry.get().strip() or "Player 1"
    player_names[1] = name2_entry.get().strip() or "Player 2"
    update_data()
    if not game_over:
        set_status("Player names updated! Ready to roll.", TEXT_MUTED)


name1_entry.bind("<Return>", save_names)
name2_entry.bind("<Return>", save_names)

save_btn = tk.Button(
    name_card,
    text="Save Names",
    bg="#0284c7",
    fg="white",
    activebackground="#0369a1",
    activeforeground="white",
    font=(FONT_FAMILY, 10, "bold"),
    relief="flat",
    cursor="hand2",
    command=save_names
)
save_btn.place(x=710, y=12, width=130, height=32)
add_hover(save_btn, "#0284c7", "#0369a1")

# ---------------- Left Card: Board ----------------
board_card = tk.Frame(
    root,
    bg=CARD_BG,
    highlightbackground=CARD_BORDER,
    highlightthickness=1
)
board_card.place(x=20, y=140, width=520, height=390)

canvas = tk.Canvas(
    board_card,
    width=BOARD_W,
    height=BOARD_H,
    bg="#f8fafc",
    highlightthickness=1,
    highlightbackground="#94a3b8"
)
canvas.place(x=14, y=19)

boxes = []

for i in range(BOARD):
    r = i // COLS
    c = i % COLS

    x1 = c * SIZE
    y1 = r * SIZE
    x2 = x1 + SIZE
    y2 = y1 + SIZE

    if i == 0:
        fill_color = "#bbf7d0"
        outline_color = "#16a34a"
    elif i == BOARD - 1:
        fill_color = "#fef08a"
        outline_color = "#ca8a04"
    elif (r + c) % 2 == 0:
        fill_color = "#f8fafc"
        outline_color = "#cbd5e1"
    else:
        fill_color = "#e0f2fe"
        outline_color = "#cbd5e1"

    rect = canvas.create_rectangle(
        x1, y1, x2, y2,
        fill=fill_color,
        outline=outline_color,
        width=1.5
    )
    boxes.append(rect)

    if i == 0:
        canvas.create_text(
            x1 + SIZE / 2, y1 + 14,
            text="START",
            font=(FONT_FAMILY, 8, "bold"),
            fill="#15803d"
        )
    elif i == BOARD - 1:
        canvas.create_text(
            x1 + SIZE / 2, y1 + 14,
            text="END",
            font=(FONT_FAMILY, 9, "bold"),
            fill="#a16207"
        )
    else:
        canvas.create_text(
            x1 + 12, y1 + 12,
            text=str(i),
            font=(FONT_FAMILY, 8, "bold"),
            fill="#475569"
        )


def draw_tokens():
    canvas.delete("token")

    same_box = (
        player_pos[0] != -1
        and player_pos[1] != -1
        and player_pos[0] == player_pos[1]
    )

    for idx in (0, 1):
        pos = player_pos[idx]
        if pos == -1:
            continue

        r = pos // COLS
        c = pos % COLS
        cx = c * SIZE + SIZE / 2
        cy = r * SIZE + SIZE / 2 + 8

        if same_box:
            radius = 12
            offset_x = -13 if idx == 0 else 13
        else:
            radius = 15
            offset_x = 0

        tx = cx + offset_x
        ty = cy
        color = P1_COLOR if idx == 0 else P2_COLOR
        tag_text = "P1" if idx == 0 else "P2"

        # Drop shadow
        canvas.create_oval(
            tx - radius + 1.5, ty - radius + 2,
            tx + radius + 1.5, ty + radius + 2,
            fill="#94a3b8", outline="", tags="token"
        )
        # Token circle
        canvas.create_oval(
            tx - radius, ty - radius,
            tx + radius, ty + radius,
            fill=color, outline="white", width=2, tags="token"
        )
        # Label inside token
        canvas.create_text(
            tx, ty,
            text=tag_text,
            fill="white",
            font=(FONT_FAMILY, 7 if same_box else 8, "bold"),
            tags="token"
        )

    # Highlight END tile when won
    if game_over:
        canvas.itemconfig(boxes[BOARD - 1], fill="#4ade80", outline="#15803d")
    else:
        canvas.itemconfig(boxes[BOARD - 1], fill="#fef08a", outline="#ca8a04")


# ---------------- Right Card: Controls & Info ----------------
info_card = tk.Frame(
    root,
    bg=CARD_BG,
    highlightbackground=CARD_BORDER,
    highlightthickness=1
)
info_card.place(x=556, y=140, width=324, height=390)

turn_label = tk.Label(
    info_card,
    text="● Player 1's Turn",
    bg=P1_LIGHT,
    fg=P1_COLOR,
    font=(FONT_FAMILY, 12, "bold"),
    pady=6
)
turn_label.place(x=16, y=12, width=292, height=34)

# Dice Canvas (3D rounded die with pips)
dice_canvas = tk.Canvas(
    info_card,
    width=120,
    height=120,
    bg=CARD_BG,
    highlightthickness=0
)
dice_canvas.place(x=102, y=54)

PIP_MAP = {
    1: [(60, 60)],
    2: [(34, 34), (86, 86)],
    3: [(34, 34), (60, 60), (86, 86)],
    4: [(34, 34), (86, 34), (34, 86), (86, 86)],
    5: [(34, 34), (86, 34), (60, 60), (34, 86), (86, 86)],
    6: [(34, 30), (86, 30), (34, 60), (86, 60), (34, 90), (86, 90)],
}


def draw_die(value, rolling=False):
    dice_canvas.delete("all")
    # Soft drop shadow
    round_rect(dice_canvas, 14, 16, 110, 112, r=20, fill="#cbd5e1", outline="")
    # Main die body
    face_bg = "#fef9c3" if rolling else "#ffffff"
    border_col = "#f59e0b" if rolling else "#94a3b8"
    round_rect(
        dice_canvas, 10, 10, 106, 106, r=20,
        fill=face_bg, outline=border_col, width=2
    )

    if value == 1:
        pip_color = "#dc2626"
        pip_r = 10
    elif value == 6:
        pip_color = "#16a34a"
        pip_r = 8.5
    else:
        pip_color = "#1e293b"
        pip_r = 8.5

    for px, py in PIP_MAP[value]:
        # Offset slightly to align inside (10..106)
        x = px - 2
        y = py - 2
        dice_canvas.create_oval(
            x - pip_r, y - pip_r,
            x + pip_r, y + pip_r,
            fill=pip_color, outline=""
        )


draw_die(1)

# Score Cards
p1_card = tk.Frame(info_card, bg=P1_LIGHT, highlightbackground="#fca5a5", highlightthickness=1)
p1_card.place(x=16, y=184, width=292, height=34)

score1_label = tk.Label(
    p1_card,
    text="Player 1 : 0 / 34",
    bg=P1_LIGHT,
    fg=P1_COLOR,
    font=(FONT_FAMILY, 10, "bold"),
    anchor="w"
)
score1_label.pack(side="left", padx=10)

att1_label = tk.Label(
    p1_card,
    text="Rolls: 0",
    bg=P1_LIGHT,
    fg="#7f1d1d",
    font=(FONT_FAMILY, 9)
)
att1_label.pack(side="right", padx=10)

p2_card = tk.Frame(info_card, bg=P2_LIGHT, highlightbackground="#93c5fd", highlightthickness=1)
p2_card.place(x=16, y=224, width=292, height=34)

score2_label = tk.Label(
    p2_card,
    text="Player 2 : 0 / 34",
    bg=P2_LIGHT,
    fg=P2_COLOR,
    font=(FONT_FAMILY, 10, "bold"),
    anchor="w"
)
score2_label.pack(side="left", padx=10)

att2_label = tk.Label(
    p2_card,
    text="Rolls: 0",
    bg=P2_LIGHT,
    fg="#1e3a8a",
    font=(FONT_FAMILY, 9)
)
att2_label.pack(side="right", padx=10)

# History
tk.Label(
    info_card,
    text="Roll History",
    bg=CARD_BG,
    fg=TEXT_DARK,
    font=(FONT_FAMILY, 10, "bold")
).place(x=16, y=268)

history_frame = tk.Frame(
    info_card,
    bg="#f8fafc",
    highlightbackground=CARD_BORDER,
    highlightthickness=1
)
history_frame.place(x=16, y=290, width=292, height=84)

history_scroll = tk.Scrollbar(history_frame)
history_scroll.pack(side="right", fill="y")

history_text = tk.Text(
    history_frame,
    bg="#f8fafc",
    fg=TEXT_DARK,
    font=(FONT_FAMILY, 9),
    relief="flat",
    wrap="word",
    padx=6,
    pady=4,
    yscrollcommand=history_scroll.set,
    state="disabled"
)
history_text.pack(side="left", fill="both", expand=True)
history_scroll.config(command=history_text.yview)

# ---------------- Status Banner ----------------
status_card = tk.Frame(
    root,
    bg=CARD_BG,
    highlightbackground=CARD_BORDER,
    highlightthickness=1
)
status_card.place(x=20, y=544, width=860, height=52)

status_label = tk.Label(
    status_card,
    text="Roll a 6 to enter the board! Player 1 goes first.",
    bg=CARD_BG,
    fg=TEXT_DARK,
    font=(FONT_FAMILY, 12, "bold")
)
status_label.pack(expand=True, fill="both")


def set_status(message, fg_color=TEXT_DARK, bg_color=CARD_BG):
    status_card.config(bg=bg_color)
    status_label.config(text=message, fg=fg_color, bg=bg_color)


# ---------------- Confetti Celebration ----------------
CONFETTI_COLORS = ["#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#a855f7", "#ec4899"]


def stop_confetti():
    global confetti_after_id
    if confetti_after_id is not None:
        root.after_cancel(confetti_after_id)
        confetti_after_id = None
    canvas.delete("confetti")
    confetti_items.clear()


def start_confetti():
    stop_confetti()
    for _ in range(45):
        x = random.randint(10, BOARD_W - 10)
        y = random.randint(-120, 20)
        size = random.randint(5, 9)
        color = random.choice(CONFETTI_COLORS)
        item = canvas.create_oval(
            x, y, x + size, y + size,
            fill=color, outline="", tags="confetti"
        )
        confetti_items.append((item, random.uniform(-1.5, 1.5), random.uniform(3.0, 6.5)))
    animate_confetti(55)


def animate_confetti(frames_left):
    global confetti_after_id
    if frames_left <= 0 or not game_over:
        confetti_after_id = None
        return
    for item, dx, dy in confetti_items:
        canvas.move(item, dx, dy)
    confetti_after_id = root.after(40, lambda: animate_confetti(frames_left - 1))


# ---------------- Update UI ----------------
def update_data():
    pos0 = 0 if player_pos[0] == -1 else player_pos[0]
    pos1 = 0 if player_pos[1] == -1 else player_pos[1]

    score1_label.config(text=f"{player_names[0]} : {pos0} / {BOARD - 1}")
    att1_label.config(text=f"Rolls: {attempts[0]}")

    score2_label.config(text=f"{player_names[1]} : {pos1} / {BOARD - 1}")
    att2_label.config(text=f"Rolls: {attempts[1]}")

    if game_over:
        turn_label.config(
            text="🏆 Game Over",
            bg="#dcfce7",
            fg="#15803d"
        )
    elif current_player == 0:
        turn_label.config(
            text=f"● {player_names[0]}'s Turn",
            bg=P1_LIGHT,
            fg=P1_COLOR
        )
    else:
        turn_label.config(
            text=f"● {player_names[1]}'s Turn",
            bg=P2_LIGHT,
            fg=P2_COLOR
        )

    history_text.config(state="normal")
    history_text.delete(1.0, tk.END)
    history_text.insert(
        tk.END,
        f"{player_names[0]}: " + (" ".join(map(str, history[0])) or "—")
    )
    history_text.insert(
        tk.END,
        f"\n\n{player_names[1]}: " + (" ".join(map(str, history[1])) or "—")
    )
    history_text.see(tk.END)
    history_text.config(state="disabled")

    draw_tokens()


# ---------------- Roll Dice with Animation ----------------
def roll_dice():
    global is_rolling
    if game_over or is_rolling:
        return

    click_sound()
    is_rolling = True
    roll_btn.config(state="disabled", bg="#94a3b8")
    animate_roll(6)


def animate_roll(frames_left):
    global roll_after_id
    if frames_left > 0:
        draw_die(random.randint(1, 6), rolling=True)
        roll_after_id = root.after(55, lambda: animate_roll(frames_left - 1))
    else:
        roll_after_id = None
        finish_roll()


def finish_roll():
    global current_player, game_over, is_rolling

    dice = random.randint(1, 6)
    draw_die(dice, rolling=False)

    pname = player_names[current_player]
    attempts[current_player] += 1
    history[current_player].append(dice)

    extra_turn = False
    status_bg = CARD_BG
    status_fg = TEXT_DARK

    if player_pos[current_player] == -1:
        if dice == 6:
            player_pos[current_player] = 0
            extra_turn = True
            status_msg = f"🎉 {pname} rolled 6 and entered START! Roll again."
            status_fg = "#15803d"
        else:
            status_msg = f"{pname} rolled {dice} — need a 6 to enter the board."
            status_fg = TEXT_MUTED
    else:
        target = player_pos[current_player] + dice
        if target < BOARD:
            player_pos[current_player] = target
            if dice == 6 and target != BOARD - 1:
                extra_turn = True
                status_msg = f"🔥 {pname} rolled 6! Moved to box {target} — extra turn!"
                status_fg = "#15803d"
            else:
                status_msg = f"{pname} rolled {dice} and moved to box {target}."
        else:
            needed = (BOARD - 1) - player_pos[current_player]
            if dice == 6:
                extra_turn = True
                status_msg = f"{pname} rolled 6 — need exact {needed} to win! Extra turn."
            else:
                status_msg = f"{pname} rolled {dice} — need exact {needed} to reach END."
            status_fg = "#b45309"

    # Winner check
    if player_pos[current_player] == BOARD - 1:
        game_over = True
        status_msg = (
            f"🏆 {pname} WINS!  "
            f"({player_names[0]}: {attempts[0]} rolls  |  "
            f"{player_names[1]}: {attempts[1]} rolls)"
        )
        status_fg = "#15803d"
        status_bg = "#dcfce7"
        start_confetti()
    elif not extra_turn:
        current_player = 1 - current_player

    is_rolling = False
    if not game_over:
        roll_btn.config(state="normal", bg="#16a34a")

    set_status(status_msg, status_fg, status_bg)
    update_data()


# ---------------- Reset ----------------
def reset_game():
    global current_player, game_over, is_rolling, roll_after_id

    click_sound()
    if roll_after_id is not None:
        root.after_cancel(roll_after_id)
        roll_after_id = None
    stop_confetti()

    player_pos[0] = -1
    player_pos[1] = -1
    history[0].clear()
    history[1].clear()
    attempts[0] = 0
    attempts[1] = 0
    current_player = 0
    game_over = False
    is_rolling = False

    draw_die(1)
    roll_btn.config(state="normal", bg="#16a34a")
    set_status("Game reset! Roll a 6 to enter the board.", TEXT_DARK, CARD_BG)
    update_data()


# ---------------- Exit ----------------
def exit_game():
    click_sound()
    if roll_after_id is not None:
        root.after_cancel(roll_after_id)
    stop_confetti()
    root.after(150, root.destroy)


# ---------------- Bottom Buttons ----------------
button_frame = tk.Frame(root, bg=BG)
button_frame.pack(side="bottom", fill="x", padx=12, pady=16)

roll_btn = tk.Button(
    button_frame,
    text="🎲  Roll Dice",
    bg="#16a34a",
    fg="white",
    activebackground="#15803d",
    activeforeground="white",
    disabledforeground="#e2e8f0",
    font=(FONT_FAMILY, 12, "bold"),
    relief="flat",
    cursor="hand2",
    pady=10,
    command=roll_dice
)
roll_btn.pack(side="left", expand=True, fill="x", padx=8)
add_hover(roll_btn, "#16a34a", "#15803d")

reset_btn = tk.Button(
    button_frame,
    text="↻  Reset Game",
    bg="#f59e0b",
    fg="white",
    activebackground="#d97706",
    activeforeground="white",
    font=(FONT_FAMILY, 12, "bold"),
    relief="flat",
    cursor="hand2",
    pady=10,
    command=reset_game
)
reset_btn.pack(side="left", expand=True, fill="x", padx=8)
add_hover(reset_btn, "#f59e0b", "#d97706")

exit_btn = tk.Button(
    button_frame,
    text="✕  Exit",
    bg="#ef4444",
    fg="white",
    activebackground="#dc2626",
    activeforeground="white",
    font=(FONT_FAMILY, 12, "bold"),
    relief="flat",
    cursor="hand2",
    pady=10,
    command=exit_game
)
exit_btn.pack(side="left", expand=True, fill="x", padx=8)
add_hover(exit_btn, "#ef4444", "#dc2626")

# ---------------- Start ----------------
update_data()
root.mainloop()
