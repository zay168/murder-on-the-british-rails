# ============================================================
# MURDER ON THE BRITISH RAILS - GRAPHICAL CLIENT
# Werewolf Edition - Oregon Trail Aesthetic
# Compatible EduPython (standard tkinter)
# ============================================================

import socket
import threading
import tkinter as tk
from tkinter import messagebox
import random
import time

# ============================================================
# CONFIGURATION
# ============================================================
DEFAULT_IP = "127.0.0.1"
PORT = 5000

# Train Rooms
ROOMS = ["Room 1", "Room 2", "Toilets", "Kitchen"]
ROOM_ICONS = {"Room 1": "\u2302", "Room 2": "\u2302", "Toilets": "\u2616", "Kitchen": "\u2615"}
ROOM_COLORS = {"Room 1": "#2a1a3c", "Room 2": "#1a3a5c", "Toilets": "#1a3c2a", "Kitchen": "#3c2a1a"}

# Oregon Trail palette
C = {
    "bg": "#0f0f1a", "panel": "#151525", "card": "#1c1c30",
    "amber": "#e8b931", "amber_dk": "#c49a1e", "amber_lt": "#ffd65c",
    "green": "#33cc55", "green_dk": "#228b22", "crt": "#33ff33",
    "red": "#e74c3c", "red_dk": "#c0392b",
    "blue": "#3498db", "purple": "#9b59b6",
    "white": "#ecf0f1", "gray": "#7f8c8d", "dim": "#4a4a5a",
    "border": "#2c2c40", "rail": "#4a4a4a",
    "night_bg": "#07070e", "day_sky": "#1a2a4a",
    "moon": "#f1c40f", "sun": "#f39c12",
    "blood": "#8b0000", "locked": "#27ae60",
}
FONT = "Consolas"
FONT_TITLE = "Georgia"

# ============================================================
# MAIN CLASS
# ============================================================
class MurderTrainGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Murder on the British Rails")
        self.root.configure(bg=C["bg"])
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        self.player_name = ""
        self.current_room = "Room 1"
        self.keys = 0
        self.role = "passenger"
        self.alive = True
        self.phase = "lobby"
        self.day_number = 0
        self.locked = False
        self.connected = False
        self.sock = None
        self.current_question = None
        self.other_players = {}
        self.timer_val = 0

        self.build_connection_screen()
        self.root.bind("<Configure>", self.on_resize)
        self.root.mainloop()

    # ============================================================
    # CONNECTION SCREEN
    # ============================================================
    def build_connection_screen(self):
        self.clear_root()
        self.conn_canvas = tk.Canvas(self.root, bg=C["bg"], highlightthickness=0)
        self.conn_canvas.pack(fill="both", expand=True)
        self.root.update_idletasks()
        w, h = max(self.root.winfo_width(), 1200), max(self.root.winfo_height(), 800)

        # Stars
        for _ in range(100):
            x, y = random.randint(0, w), random.randint(0, h // 2)
            s = random.choice([1, 1, 2])
            self.conn_canvas.create_oval(x, y, x+s, y+s, fill=random.choice(["#fff", "#ddd", "#aaa"]), outline="")

        # Moon
        self.conn_canvas.create_oval(w-90, 25, w-50, 65, fill=C["moon"], outline="")
        self.conn_canvas.create_oval(w-82, 20, w-48, 56, fill=C["bg"], outline="")

        cx = w // 2
        # Title
        self.conn_canvas.create_text(cx, 80, text="M U R D E R   O N   T H E", font=(FONT, 14), fill=C["amber"], anchor="center")
        self.conn_canvas.create_text(cx, 120, text="B R I T I S H   R A I L S", font=(FONT_TITLE, 38, "bold"), fill=C["white"], anchor="center")
        self.conn_canvas.create_line(cx-250, 155, cx+250, 155, fill=C["amber"], width=2)
        self.conn_canvas.create_text(cx, 175, text="\u2620  Werewolf Edition  \u2620", font=(FONT, 12), fill=C["gray"], anchor="center")

        # Train drawing
        self._draw_title_train(cx, 260)

        # Connection form
        fy = 370
        self.conn_canvas.create_rectangle(cx-200, fy, cx+200, fy+260, fill=C["panel"], outline=C["border"], width=2)
        self.conn_canvas.create_text(cx, fy+25, text="Server IP", font=(FONT, 10), fill=C["gray"])
        self.ip_entry = tk.Entry(self.root, font=(FONT, 13), bg=C["card"], fg=C["crt"], insertbackground=C["crt"], justify="center", relief="flat")
        self.ip_entry.insert(0, DEFAULT_IP)
        self.conn_canvas.create_window(cx, fy+55, window=self.ip_entry, width=280, height=30)

        self.conn_canvas.create_text(cx, fy+90, text="Detective Name", font=(FONT, 10), fill=C["gray"])
        self.name_entry = tk.Entry(self.root, font=(FONT, 13), bg=C["card"], fg=C["crt"], insertbackground=C["crt"], justify="center", relief="flat")
        self.conn_canvas.create_window(cx, fy+120, window=self.name_entry, width=280, height=30)

        btn = tk.Button(self.root, text="\u25B6  BOARD THE TRAIN", font=(FONT, 13, "bold"), bg=C["amber"], fg=C["bg"],
                        activebackground=C["amber_lt"], relief="flat", cursor="hand2", command=self.connect_to_server)
        self.conn_canvas.create_window(cx, fy+180, window=btn, width=260, height=42)

        self.conn_canvas.create_text(cx, fy+230, text="Minimum 3 players | 1 killer among you", font=(FONT, 9), fill=C["dim"])
        self.name_entry.bind("<Return>", lambda e: self.connect_to_server())
        self.name_entry.focus_set()

    def _draw_title_train(self, cx, cy):
        c = self.conn_canvas
        # Rails
        c.create_line(cx-350, cy+45, cx+350, cy+45, fill=C["rail"], width=3)
        for x in range(cx-350, cx+350, 25):
            c.create_line(x, cy+40, x, cy+50, fill=C["rail"], width=2)
        # Locomotive
        lx = cx - 320
        c.create_rectangle(lx, cy-15, lx+60, cy+40, fill="#5a1010", outline=C["amber_dk"])
        c.create_rectangle(lx+10, cy-30, lx+25, cy-10, fill="#333", outline="#555")
        c.create_rectangle(lx+8, cy+2, lx+52, cy+18, fill=C["moon"], outline="")
        # Smoke
        for dx in range(-30, 15, 12):
            sz = random.randint(6, 16)
            c.create_oval(lx+15+dx, cy-35-sz, lx+15+dx+sz, cy-35, fill=C["gray"], outline="")
        # Wagons
        wagon_w = 130
        for i, rname in enumerate(ROOMS):
            x = lx + 70 + i * (wagon_w + 6)
            col = ROOM_COLORS[rname]
            c.create_rectangle(x, cy-10, x+wagon_w, cy+40, fill=col, outline=C["amber_dk"])
            c.create_rectangle(x+3, cy-18, x+wagon_w-3, cy-6, fill=col, outline="")
            for j in range(3):
                wx = x + 12 + j * 40
                c.create_rectangle(wx, cy+2, wx+28, cy+18, fill=C["moon"], outline="")
            c.create_oval(x+10, cy+34, x+24, cy+48, fill="#333", outline="#555")
            c.create_oval(x+wagon_w-24, cy+34, x+wagon_w-10, cy+48, fill="#333", outline="#555")
            c.create_text(x+wagon_w//2, cy+60, text=rname, font=(FONT, 8), fill=C["dim"])

    # ============================================================
    # SERVER CONNECTION
    # ============================================================
    def connect_to_server(self):
        ip = self.ip_entry.get().strip() or DEFAULT_IP
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Enter your detective name!")
            return
        self.player_name = name
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5)
            self.sock.connect((ip, PORT))
            self.sock.settimeout(None)
            self.connected = True
            self.sock.recv(4096)  # welcome
            self.sock.send(f"JOIN|{name}\n".encode())
            time.sleep(0.3)
            threading.Thread(target=self.listen_server, daemon=True).start()
            self.build_lobby_screen()
        except ConnectionRefusedError:
            messagebox.showerror("Error", "Could not connect.\nCheck if the server is running.")
        except socket.timeout:
            messagebox.showerror("Error", "Connection timeout.\nCheck the IP address.")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")

    def listen_server(self):
        buf = ""
        while self.connected:
            try:
                data = self.sock.recv(4096).decode()
                if not data:
                    break
                buf += data
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    line = line.strip()
                    if line:
                        self.root.after(0, self.handle_msg, line)
            except:
                break

    def send_cmd(self, cmd):
        if self.connected and self.sock:
            try:
                self.sock.send((cmd + "\n").encode())
            except:
                self.add_log("Connection lost!", "error")

    # ============================================================
    # MESSAGE HANDLER
    # ============================================================
    def handle_msg(self, msg):
        parts = msg.split("|")
        t = parts[0]

        if t == "INFO":
            self.add_log(parts[1] if len(parts) > 1 else msg, "info")

        elif t == "ERROR":
            self.add_log("ERROR: " + (parts[1] if len(parts) > 1 else msg), "error")

        elif t == "ROLE":
            self.role = parts[1] if len(parts) > 1 else "passenger"
            if self.role == "killer":
                self.add_log("*** YOU ARE THE KILLER! Eliminate the passengers! ***", "killer")
            else:
                self.add_log("You are a PASSENGER. Survive and find the killer!", "success")

        elif t == "PHASE":
            phase = parts[1] if len(parts) > 1 else "day"
            self.phase = phase
            if phase == "day":
                self.day_number = int(parts[2]) if len(parts) > 2 else self.day_number + 1
                self.locked = False
                if not hasattr(self, 'train_canvas'):
                    self.build_game_screen()
                self.update_phase_display()
            elif phase == "night" or phase == "voting":
                self.update_phase_display()

        elif t == "TIMER":
            try:
                self.timer_val = int(parts[1])
            except:
                pass
            self.update_timer_label()

        elif t == "OK":
            if len(parts) > 1:
                if parts[1] == "MOVED" and len(parts) > 2:
                    self.current_room = parts[2]
                    self.update_all()
                    self.add_log(f"Moved to {parts[2]}", "success")
                elif parts[1] == "LOCKED":
                    self.locked = True
                    self.add_log(f"Room locked! \u2705", "success")
                    self.update_all()
                elif parts[1] == "ATTACK":
                    self.add_log(f"Attacking {parts[2]}...", "killer")
                elif parts[1] == "VOTED":
                    self.add_log(f"Vote registered against {parts[2]}", "info")
                elif parts[1] == "STARTING":
                    self.add_log("Game starting...", "success")

        elif t == "QUESTION":
            self.current_question = {"id": parts[1], "question": parts[2] if len(parts) > 2 else "?",
                                     "options": parts[3].split(" | ") if len(parts) > 3 else []}
            self.show_question()

        elif t == "CORRECT":
            txt = parts[1] if len(parts) > 1 else "Correct answer!"
            if "KEY" in txt.upper():
                self.keys += 1
            self.add_log(txt, "success")
            self.show_popup("CORRECT!", txt, "green")
            self.hide_question()
            self.update_info()

        elif t == "WRONG":
            txt = parts[1] if len(parts) > 1 else "Wrong answer"
            self.add_log(txt, "error")
            self.show_popup("WRONG", txt, "red")
            self.hide_question()

        elif t == "PLAYERLIST":
            self.other_players = {}
            for p in parts[1:]:
                if not p: continue
                info = p.split(":")
                if len(info) >= 4:
                    pname, proom, pstatus, pkeys = info[0], info[1], info[2], info[3]
                    if pname != self.player_name:
                        self.other_players[pname] = {"room": proom, "alive": pstatus == "ALIVE", "keys": int(pkeys)}
                    else:
                        self.current_room = proom
                        self.alive = (pstatus == "ALIVE")
                        try: self.keys = int(pkeys)
                        except: pass
            self.update_all()

        elif t == "VOTELIST":
            alive_names = [p for p in parts[1:] if p]
            self.show_vote_panel(alive_names)

        elif t == "NIGHTINFO":
            info_parts = [p for p in parts[1:] if p]
            for ip in info_parts:
                self.add_log(f"  \u2022 {ip.replace(':', ' -> ')}", "killer")

        elif t == "DEATH":
            victim = parts[1] if len(parts) > 1 else "?"
            room = parts[2] if len(parts) > 2 else "?"
            if victim == self.player_name:
                self.alive = False
                self.show_death_screen()
            self.add_log(f"\u2620 {victim} died in {room}!", "death")

        elif t == "VOTED_OUT":
            name = parts[1] if len(parts) > 1 else "?"
            was_killer = parts[2] == "True" if len(parts) > 2 else False
            if name == self.player_name:
                self.alive = False
            if was_killer:
                self.add_log(f"\u2694 {name} was THE KILLER! Passengers win!", "success")
            else:
                self.add_log(f"\u2620 {name} was innocent... (by vote)", "error")

        elif t == "GAMEOVER":
            side = parts[1] if len(parts) > 1 else "?"
            killer = parts[2] if len(parts) > 2 else "?"
            self.show_endgame(side, killer)

        elif t == "CHAT":
            sender = parts[1] if len(parts) > 1 else "?"
            msg_text = "|".join(parts[2:]) if len(parts) > 2 else ""
            self.add_log(f"[{sender}] {msg_text}", "chat")

        elif t == "STATUS":
            for part in parts[1:]:
                if part.startswith("Room:"): self.current_room = part[5:]
                elif part.startswith("Keys:"): 
                    try: self.keys = int(part[5:])
                    except: pass
                elif part.startswith("Phase:"): self.phase = part[6:]
                elif part.startswith("Day:"): 
                    try: self.day_number = int(part[4:])
                    except: pass
                elif part.startswith("Locked:"): self.locked = part[7:] == "True"
            self.update_all()

    # ============================================================
    # LOBBY SCREEN
    # ============================================================
    def build_lobby_screen(self):
        self.clear_root()
        self.lobby_frame = tk.Frame(self.root, bg=C["bg"])
        self.lobby_frame.pack(fill="both", expand=True)

        tk.Label(self.lobby_frame, text="\u2620 MURDER ON THE BRITISH RAILS \u2620", font=(FONT_TITLE, 22, "bold"),
                 bg=C["bg"], fg=C["amber"]).pack(pady=(40, 5))
        tk.Label(self.lobby_frame, text="Werewolf Edition", font=(FONT, 12), bg=C["bg"], fg=C["gray"]).pack()
        tk.Frame(self.lobby_frame, bg=C["amber"], height=2).pack(fill="x", padx=200, pady=15)

        tk.Label(self.lobby_frame, text=f"Logged in as: {self.player_name}", font=(FONT, 13),
                 bg=C["bg"], fg=C["crt"]).pack(pady=5)

        tk.Label(self.lobby_frame, text="WAITING FOR PLAYERS...", font=(FONT, 14, "bold"),
                 bg=C["bg"], fg=C["amber"]).pack(pady=(20, 10))

        self.lobby_players_frame = tk.Frame(self.lobby_frame, bg=C["panel"])
        self.lobby_players_frame.pack(padx=300, fill="x", pady=5)
        self.lobby_players_label = tk.Label(self.lobby_players_frame, text="...", font=(FONT, 11),
                                            bg=C["panel"], fg=C["white"], pady=15, padx=20, justify="left")
        self.lobby_players_label.pack(fill="x")

        tk.Label(self.lobby_frame, text=f"Minimum 3 players to start", font=(FONT, 10),
                 bg=C["bg"], fg=C["dim"]).pack(pady=10)

        start_btn = tk.Button(self.lobby_frame, text="\u25B6  START GAME", font=(FONT, 14, "bold"),
                              bg=C["green"], fg="white", activebackground=C["green_dk"], relief="flat",
                              cursor="hand2", command=lambda: self.send_cmd("START"), padx=30, pady=12)
        start_btn.pack(pady=20)

        self.log_frame_lobby = tk.Frame(self.lobby_frame, bg=C["card"])
        self.log_frame_lobby.pack(fill="both", expand=True, padx=40, pady=(10, 20))
        self.log_text = tk.Text(self.log_frame_lobby, bg=C["card"], fg=C["gray"], font=(FONT, 9),
                                relief="flat", wrap="word", state="disabled", height=6, padx=10, pady=10)
        self.log_text.pack(fill="both", expand=True)
        self._setup_log_tags()

        self.add_log(f"Welcome {self.player_name}! Waiting for other players...", "info")
        self.send_cmd("STATUS")

    # ============================================================
    # GAME SCREEN
    # ============================================================
    def build_game_screen(self):
        self.clear_root()

        hdr = tk.Frame(self.root, bg=C["bg"], height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="\u2620 MURDER ON THE BRITISH RAILS \u2620", font=(FONT_TITLE, 14, "bold"),
                 bg=C["bg"], fg=C["amber"]).pack(side="left", padx=15)
        self.timer_label = tk.Label(hdr, text="", font=(FONT, 12, "bold"), bg=C["bg"], fg=C["red"])
        self.timer_label.pack(side="right", padx=15)
        self.phase_label = tk.Label(hdr, text="DAY 1", font=(FONT, 12, "bold"), bg=C["bg"], fg=C["sun"])
        self.phase_label.pack(side="right", padx=15)
        self.role_label = tk.Label(hdr, text=f"[{self.role.upper()}] {self.player_name}",
                                   font=(FONT, 11), bg=C["bg"],
                                   fg=C["red"] if self.role == "killer" else C["crt"])
        self.role_label.pack(side="right", padx=15)

        tk.Frame(self.root, bg=C["amber"], height=2).pack(fill="x")

        main = tk.Frame(self.root, bg=C["bg"])
        main.pack(fill="both", expand=True)

        left = tk.Frame(main, bg=C["bg"])
        left.pack(side="left", fill="both", expand=True)

        self.train_canvas = tk.Canvas(left, bg=C["bg"], highlightthickness=0, height=280)
        self.train_canvas.pack(fill="x", padx=10, pady=10)

        self.actions_frame = tk.Frame(left, bg=C["bg"])
        self.actions_frame.pack(fill="x", padx=10, pady=5)
        self._build_actions()

        chat_frame = tk.Frame(left, bg=C["bg"])
        chat_frame.pack(fill="x", padx=10, pady=(0, 5))
        self.chat_entry = tk.Entry(chat_frame, font=(FONT, 10), bg=C["card"], fg=C["white"],
                                   insertbackground=C["white"], relief="flat")
        self.chat_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 5))
        self.chat_entry.bind("<Return>", lambda e: self._send_chat())
        tk.Button(chat_frame, text="Send", font=(FONT, 9), bg=C["blue"], fg="white",
                  relief="flat", command=self._send_chat, padx=10).pack(side="right")

        tk.Label(left, text="LOGBOOK", font=(FONT, 9, "bold"), bg=C["bg"], fg=C["dim"],
                 anchor="w").pack(fill="x", padx=12, pady=(5, 0))
        log_f = tk.Frame(left, bg=C["card"])
        log_f.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log_text = tk.Text(log_f, bg=C["card"], fg=C["gray"], font=(FONT, 9), relief="flat",
                                wrap="word", state="disabled", padx=8, pady=8)
        self.log_text.pack(fill="both", expand=True)
        self._setup_log_tags()

        right = tk.Frame(main, bg=C["panel"], width=280)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._build_right_panel(right)

        self.root.update_idletasks()
        self.update_all()

    def _build_actions(self):
        tk.Label(self.actions_frame, text="ACTIONS", font=(FONT, 10, "bold"), bg=C["bg"],
                 fg=C["dim"]).pack(anchor="w", pady=(2, 4))
        bf = tk.Frame(self.actions_frame, bg=C["bg"])
        bf.pack(fill="x")

        btns = [
            ("\u2B05 Left", self.move_left, C["blue"]),
            ("Right \u27A1", self.move_right, C["blue"]),
            ("\u2753 Question", lambda: self.send_cmd("QUESTION"), C["green"]),
            ("\u2694 Status", lambda: self.send_cmd("STATUS"), C["purple"]),
        ]

        if self.role == "killer":
            btns.append(("\u2620 Attack", self.show_attack_panel, C["red"]))
        btns.append(("\U0001F512 Lock", lambda: self.send_cmd("LOCK"), C["locked"]))

        for i, (txt, cmd, bg) in enumerate(btns):
            b = tk.Button(bf, text=txt, font=(FONT, 10, "bold"), bg=bg, fg="white",
                          relief="flat", cursor="hand2", command=cmd, padx=10, pady=6)
            b.grid(row=0, column=i, padx=3, pady=2, sticky="ew")
            bf.columnconfigure(i, weight=1)

    def _build_right_panel(self, parent):
        tk.Label(parent, text="DETECTIVE FILE", font=(FONT_TITLE, 12, "bold"), bg=C["panel"],
                 fg=C["amber"]).pack(fill="x", padx=12, pady=(12, 3))
        tk.Frame(parent, bg=C["amber"], height=1).pack(fill="x", padx=12, pady=2)

        self.info_frame = tk.Frame(parent, bg=C["panel"])
        self.info_frame.pack(fill="x", padx=12, pady=5)
        self.lbl_name = tk.Label(self.info_frame, text=f"Name: {self.player_name}", font=(FONT, 9),
                                  bg=C["panel"], fg=C["white"], anchor="w")
        self.lbl_name.pack(fill="x")
        self.lbl_room = tk.Label(self.info_frame, text=f"Room: {self.current_room}", font=(FONT, 9),
                                  bg=C["panel"], fg=C["white"], anchor="w")
        self.lbl_room.pack(fill="x")
        self.lbl_keys = tk.Label(self.info_frame, text=f"Keys: {self.keys} \U0001F511", font=(FONT, 9, "bold"),
                                  bg=C["panel"], fg=C["amber"], anchor="w")
        self.lbl_keys.pack(fill="x")
        self.lbl_role = tk.Label(self.info_frame, text=f"Role: {self.role.upper()}", font=(FONT, 9, "bold"),
                                  bg=C["panel"], fg=C["red"] if self.role == "killer" else C["green"], anchor="w")
        self.lbl_role.pack(fill="x")
        self.lbl_alive = tk.Label(self.info_frame, text="Status: ALIVE", font=(FONT, 9),
                                   bg=C["panel"], fg=C["green"], anchor="w")
        self.lbl_alive.pack(fill="x")

        tk.Frame(parent, bg=C["border"], height=1).pack(fill="x", padx=12, pady=8)
        tk.Label(parent, text="PASSENGERS", font=(FONT_TITLE, 11, "bold"), bg=C["panel"],
                 fg=C["amber"]).pack(fill="x", padx=12, pady=(0, 3))
        tk.Frame(parent, bg=C["amber"], height=1).pack(fill="x", padx=12, pady=2)

        self.players_list_frame = tk.Frame(parent, bg=C["panel"])
        self.players_list_frame.pack(fill="both", expand=True, padx=10, pady=5)

    # ============================================================
    # TRAIN DRAWING
    # ============================================================
    def update_train_display(self):
        if not hasattr(self, 'train_canvas'): return
        c = self.train_canvas
        c.delete("all")
        cw = max(c.winfo_width(), 900)
        ch = 280
        is_night = self.phase in ("night",)

        sky_color = C["night_bg"] if is_night else C["day_sky"]
        c.create_rectangle(0, 0, cw, ch, fill=sky_color, outline="")

        if is_night:
            for _ in range(40):
                x, y = random.randint(0, cw), random.randint(0, 90)
                s = random.choice([1, 1, 2])
                c.create_oval(x, y, x+s, y+s, fill="#fff", outline="")
            c.create_oval(cw-75, 15, cw-40, 50, fill=C["moon"], outline="")
            c.create_oval(cw-68, 10, cw-38, 44, fill=sky_color, outline="")
        else:
            c.create_oval(cw-70, 15, cw-35, 50, fill=C["sun"], outline="")

        pts = [0, 150]
        for x in range(0, cw+50, 40):
            pts.extend([x, 135 + random.randint(-12, 12)])
        pts.extend([cw, 150, cw, ch, 0, ch])
        c.create_polygon(pts, fill="#0d1520" if is_night else "#0f1a2a", outline="")

        ry = 215
        c.create_line(0, ry, cw, ry, fill="#666", width=3)
        c.create_line(0, ry+7, cw, ry+7, fill="#666", width=3)
        for x in range(0, cw, 22):
            c.create_line(x, ry-2, x, ry+9, fill=C["rail"], width=2)

        loco_w = 70
        total_rooms_w = len(ROOMS) * 155 + loco_w + 30
        sx = (cw - total_rooms_w) // 2
        ly = ry - 65

        c.create_rectangle(sx, ly, sx+loco_w, ry, fill="#5a1010", outline=C["amber_dk"])
        c.create_rectangle(sx+12, ly-28, sx+28, ly-5, fill="#333", outline="#555")
        c.create_rectangle(sx+10, ly+8, sx+loco_w-10, ly+25, fill=C["moon"], outline="")
        c.create_oval(sx+8, ry-8, sx+26, ry+8, fill="#333", outline="#666", width=2)
        c.create_oval(sx+loco_w-26, ry-8, sx+loco_w-8, ry+8, fill="#333", outline="#666", width=2)
        for dx in range(-25, 15, 10):
            sz = random.randint(5, 14)
            c.create_oval(sx+20+dx, ly-30-sz, sx+20+dx+sz, ly-30, fill=C["gray"], outline="")

        room_w = 140
        gap = 6
        rx = sx + loco_w + 10

        for i, rname in enumerate(ROOMS):
            x = rx + i * (room_w + gap)
            is_current = (rname == self.current_room)
            col = ROOM_COLORS[rname]
            out_col = C["amber"] if is_current else C["border"]
            c.create_rectangle(x, ly, x+room_w, ry, fill=col, outline=out_col, width=3 if is_current else 1)
            win_col = C["moon"] if is_current else ("#554400" if is_night else "#887700")
            for j in range(3):
                wx = x + 12 + j * 42
                c.create_rectangle(wx, ly+8, wx+30, ly+25, fill=win_col, outline="#333")
            c.create_oval(x+10, ry-7, x+26, ry+7, fill="#333", outline="#666", width=2)
            c.create_oval(x+room_w-26, ry-7, x+room_w-10, ry+7, fill="#333", outline="#666", width=2)

            nc = C["amber"] if is_current else C["dim"]
            c.create_text(x+room_w//2, ry+18, text=rname, font=(FONT, 8, "bold" if is_current else ""), fill=nc)

            if is_current and self.locked:
                c.create_text(x+room_w-15, ly+15, text="\U0001F512", font=(FONT, 12), fill=C["locked"])

            if is_current:
                self._draw_stick(c, x + room_w//2 - 15, ly+30, C["crt"])
                c.create_text(x + room_w//2, ly-15, text="YOU", font=(FONT, 7, "bold"), fill=C["amber"])

            players_here = [(pn, pd) for pn, pd in self.other_players.items() if pd["room"] == rname and pd["alive"]]
            for pi, (pn, pd) in enumerate(players_here):
                px = x + 20 + (pi % 3) * 35
                self._draw_stick(c, px, ly+30, C["gray"])
                c.create_text(px+5, ry+32 + pi*12, text=pn[:8], font=(FONT, 7), fill=C["white"])

    def _draw_stick(self, c, x, y, color):
        c.create_oval(x, y, x+10, y+10, fill=color, outline="")
        c.create_line(x+5, y+10, x+5, y+25, fill=color, width=2)
        c.create_line(x, y+15, x+10, y+15, fill=color)
        c.create_line(x+5, y+25, x, y+35, fill=color)
        c.create_line(x+5, y+25, x+10, y+35, fill=color)

    # ============================================================
    # ACTIONS
    # ============================================================
    def move_left(self):
        idx = ROOMS.index(self.current_room) if self.current_room in ROOMS else 0
        if idx > 0: self.send_cmd(f"MOVE|{ROOMS[idx-1]}")
    def move_right(self):
        idx = ROOMS.index(self.current_room) if self.current_room in ROOMS else 0
        if idx < len(ROOMS) - 1: self.send_cmd(f"MOVE|{ROOMS[idx+1]}")
    def _send_chat(self):
        msg = self.chat_entry.get().strip()
        if msg:
            self.send_cmd(f"CHAT|{msg}")
            self.chat_entry.delete(0, "end")

    # ============================================================
    # QUESTION PANEL
    # ============================================================
    def show_question(self):
        if not self.current_question: return
        self.hide_question()
        self.question_frame = tk.Frame(self.root, bg=C["panel"])
        self.question_frame.place(relx=0.5, rely=0.5, anchor="center", width=500)
        
        tk.Label(self.question_frame, text=f"\u2753 QUESTION #{self.current_question['id']}", font=(FONT, 12, "bold"), bg=C["panel"], fg=C["amber"]).pack(pady=10)
        tk.Label(self.question_frame, text=self.current_question["question"], font=(FONT, 11), bg=C["panel"], fg="white", wraplength=450).pack(pady=10)

        for opt in self.current_question["options"]:
            tk.Button(self.question_frame, text=opt, font=(FONT, 10), bg=C["card"], fg="white", activebackground=C["blue"], relief="flat", command=lambda o=opt[0]: self._answer(o)).pack(fill="x", padx=20, pady=2)
        
        tk.Button(self.question_frame, text="Close", bg=C["red"], fg="white", command=self.hide_question).pack(pady=10)

    def hide_question(self):
        if hasattr(self, 'question_frame'):
            self.question_frame.destroy()
            delattr(self, 'question_frame')

    def _answer(self, letter):
        if self.current_question: self.send_cmd(f"ANSWER|{self.current_question['id']}|{letter}")

    # ============================================================
    # VOTE PANEL
    # ============================================================
    def show_vote_panel(self, alive_names):
        win = tk.Toplevel(self.root)
        win.title("VOTE")
        win.configure(bg=C["bg"])
        win.geometry("400x500")
        tk.Label(win, text="WHO IS THE KILLER?", font=(FONT_TITLE, 14, "bold"), bg=C["bg"], fg=C["red"]).pack(pady=20)
        for name in alive_names:
            tk.Button(win, text=name, font=(FONT, 12), bg=C["card"], fg="white", relief="flat", command=lambda n=name: [self.send_cmd(f"VOTE|{n}"), win.destroy()]).pack(fill="x", padx=30, pady=5)
        tk.Button(win, text="Cancel", command=win.destroy).pack(pady=20)

    # ============================================================
    # ATTACK PANEL
    # ============================================================
    def show_attack_panel(self):
        if self.phase != "night": return
        win = tk.Toplevel(self.root)
        win.title("ATTACK")
        win.configure(bg=C["bg"])
        win.geometry("400x400")
        tk.Label(win, text="CHOOSE A TARGET ROOM", font=(FONT_TITLE, 14, "bold"), bg=C["bg"], fg=C["red"]).pack(pady=20)
        for r in ROOMS:
            tk.Button(win, text=r, font=(FONT, 12), bg=C["card"], fg="white", relief="flat", command=lambda rm=r: [self.send_cmd(f"ATTACK|{rm}"), win.destroy()]).pack(fill="x", padx=30, pady=5)

    # ============================================================
    # POPUPS & END SCREENS
    # ============================================================
    def show_popup(self, title, text, color):
        messagebox.showinfo(title, text)

    def show_death_screen(self):
        self.show_popup("ELIMINATED", "You have been killed! You are now a spectator.", "red")

    def show_endgame(self, winner, killer_name):
        win = tk.Toplevel(self.root)
        win.title("GAME OVER")
        win.configure(bg=C["bg"])
        win.geometry("500x400")
        txt = "PASSENGERS WIN!" if winner == "passagers" else "KILLER WINS!"
        tk.Label(win, text=txt, font=(FONT_TITLE, 20, "bold"), bg=C["bg"], fg=C["amber"]).pack(pady=40)
        tk.Label(win, text=f"The killer was: {killer_name}", font=(FONT, 14), bg=C["bg"], fg="white").pack(pady=20)
        tk.Button(win, text="Quit", command=self.root.quit).pack(pady=30)

    # ============================================================
    # UI UPDATES
    # ============================================================
    def update_all(self):
        self.update_train_display()
        self.update_info()
        self.update_players_list()

    def update_info(self):
        if hasattr(self, 'lbl_room'): self.lbl_room.configure(text=f"Room: {self.current_room}")
        if hasattr(self, 'lbl_keys'): self.lbl_keys.configure(text=f"Keys: {self.keys} \U0001F511")
        if hasattr(self, 'lbl_alive'):
            txt = "ALIVE" if self.alive else "DEAD"
            self.lbl_alive.configure(text=f"Status: {txt}", fg=C["green"] if self.alive else C["red"])

    def update_players_list(self):
        if not hasattr(self, 'players_list_frame'): return
        for w in self.players_list_frame.winfo_children(): w.destroy()
        tk.Label(self.players_list_frame, text=f"\u25CF {self.player_name} (you)", font=(FONT, 9), bg=C["panel"], fg=C["crt"], anchor="w").pack(fill="x")
        for pn, pd in self.other_players.items():
            status = "" if pd["alive"] else " \u2620"
            tk.Label(self.players_list_frame, text=f"\u25CF {pn}{status}", font=(FONT, 9), bg=C["panel"], fg="white" if pd["alive"] else C["red"], anchor="w").pack(fill="x")
        if hasattr(self, 'lobby_players_label'):
            names = [self.player_name] + list(self.other_players.keys())
            self.lobby_players_label.configure(text="\n".join(f"  \u25CF {n}" for n in names))

    def update_phase_display(self):
        if not hasattr(self, 'phase_label'): return
        p_txt = {"day": f"DAY {self.day_number}", "night": "NIGHT", "voting": "VOTE"}.get(self.phase, "LOBBY")
        self.phase_label.configure(text=p_txt)
        self.update_train_display()

    def update_timer_label(self):
        if hasattr(self, 'timer_label'): self.timer_label.configure(text=f"\u23F1 {self.timer_val}s")

    def _setup_log_tags(self):
        self.log_text.tag_configure("info", foreground=C["blue"])
        self.log_text.tag_configure("error", foreground=C["red"])
        self.log_text.tag_configure("success", foreground=C["green"])
        self.log_text.tag_configure("killer", foreground=C["red"], font=(FONT, 9, "bold"))
        self.log_text.tag_configure("death", foreground=C["blood"], font=(FONT, 9, "bold"))
        self.log_text.tag_configure("chat", foreground="white")

    def add_log(self, text, tag="normal"):
        if not hasattr(self, 'log_text'): return
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{time.strftime('%H:%M')}] {text}\n", tag)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_root(self):
        for w in self.root.winfo_children(): w.destroy()

    def on_resize(self, event):
        if hasattr(self, 'train_canvas') and event.widget == self.root:
            self.update_train_display()

if __name__ == "__main__":
    MurderTrainGUI()
