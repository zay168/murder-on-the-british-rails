# ============================================================
# MURDER ON THE BRITISH RAILS - SERVER
# Werewolf Edition
# Compatible EduPython (Standard Python only)
# ============================================================

import socket
import threading
import random
import time

# ============================================================
# CONFIGURATION AND DATA
# ============================================================
IP = "0.0.0.0"
PORT = 5000

# Rooms from user drawing (translated to English)
ROOMS = ["Room 1", "Room 2", "Toilets", "Kitchen"]

# Quiz: 25 questions about UK culture
QUESTIONS = [
    {"id": 1, "question": "What is the capital of Scotland?", "options": ["A) London", "B) Edinburgh", "C) Cardiff", "D) Belfast"], "answer": "B"},
    {"id": 2, "question": "Who was the British Prime Minister during WWII?", "options": ["A) Tony Blair", "B) Boris Johnson", "C) Winston Churchill", "D) Margaret Thatcher"], "answer": "C"},
    {"id": 3, "question": "What is the name of the river that flows through London?", "options": ["A) The Seine", "B) The Danube", "C) The Thames", "D) The Nile"], "answer": "C"},
    {"id": 4, "question": "What is the currency of the United Kingdom?", "options": ["A) Euro", "B) Dollar", "C) Pound Sterling", "D) Yen"], "answer": "C"},
    {"id": 5, "question": "What is the national flag of the United Kingdom called?", "options": ["A) Star Spangled Banner", "B) Union Jack", "C) Tricolore", "D) Maple Leaf"], "answer": "B"},
    {"id": 6, "question": "In which London park is Speakers' Corner located?", "options": ["A) Central Park", "B) Hyde Park", "C) Regent's Park", "D) Richmond Park"], "answer": "B"},
    {"id": 7, "question": "Who wrote 'Hamlet'?", "options": ["A) Charles Dickens", "B) J.K. Rowling", "C) William Shakespeare", "D) Agatha Christie"], "answer": "C"},
    {"id": 8, "question": "Which city is famous for the Beatles?", "options": ["A) Manchester", "B) Liverpool", "C) Birmingham", "D) Leeds"], "answer": "B"},
    {"id": 9, "question": "What is the name of the bell in the Parliament clock tower?", "options": ["A) Liberty Bell", "B) Big Ben", "C) Great Tom", "D) Little John"], "answer": "B"},
    {"id": 10, "question": "Which food is typically British?", "options": ["A) Sushi", "B) Pizza", "C) Fish and Chips", "D) Tacos"], "answer": "C"},
    {"id": 11, "question": "Which Queen reigned from 1837 to 1901?", "options": ["A) Elizabeth I", "B) Victoria", "C) Anne", "D) Mary"], "answer": "B"},
    {"id": 12, "question": "What is the national summer sport in the UK?", "options": ["A) Football", "B) Cricket", "C) Rugby", "D) Tennis"], "answer": "B"},
    {"id": 13, "university": "BUCKINGHAM", "question": "Where does the Monarch officially reside in London?", "options": ["A) Tower of London", "B) Buckingham Palace", "C) Westminster Abbey", "D) Windsor Castle"], "answer": "B"},
    {"id": 14, "question": "What is the name of the famous monster in the Scottish lake?", "options": ["A) Bigfoot", "B) Nessie", "C) Godzilla", "D) Yeti"], "answer": "B"},
    {"id": 15, "question": "Which Roman wall runs across Northern England?", "options": ["A) Antonine Wall", "B) Hadrian's Wall", "C) Berlin Wall", "D) Wailing Wall"], "answer": "B"},
    {"id": 16, "question": "Which university is the oldest in the UK?", "options": ["A) Cambridge", "B) Oxford", "C) Imperial College", "D) UCL"], "answer": "B"},
    {"id": 17, "question": "What red bus is iconic to London?", "options": ["A) Single Decker", "B) Double Decker", "C) Triple Decker", "D) Quad Decker"], "answer": "B"},
    {"id": 18, "question": "What is the national flower of England?", "options": ["A) Thistle", "B) Rose", "C) Daffodil", "D) Shamrock"], "answer": "B"},
    {"id": 19, "question": "Which prehistoric site is located in Wiltshire?", "options": ["A) Carnac", "B) Stonehenge", "C) Luxor", "D) Chichén Itzá"], "answer": "B"},
    {"id": 20, "question": "Which London neighborhood is famous for its market and colors?", "options": ["A) Chelsea", "B) Notting Hill", "C) Soho", "D) Greenwich"], "answer": "B"},
    {"id": 21, "question": "What is the name of the London underground?", "options": ["A) The Subway", "B) The Tube", "C) The Metro", "D) The Rail"], "answer": "B"},
    {"id": 22, "question": "Which famous detective lives at 221B Baker Street?", "options": ["A) Hercule Poirot", "B) Sherlock Holmes", "C) Miss Marple", "D) Inspector Gadget"], "answer": "B"},
    {"id": 23, "question": "Which city hosts the grass court tennis tournament?", "options": ["A) Roland Garros", "B) Wimbledon", "C) US Open", "D) Melbourne"], "answer": "B"},
    {"id": 24, "question": "Which Prime Minister was nicknamed the 'Iron Lady'?", "options": ["A) Theresa May", "B) Margaret Thatcher", "C) Liz Truss", "D) Angela Merkel"], "answer": "B"},
    {"id": 25, "question": "Which forest was Robin Hood famous for?", "options": ["A) Sherwood", "B) Black Forest", "C) Brocéliande", "D) Amazon Forest"], "answer": "A"}
]

CLUES = [
    "The killer was seen near the Cuisine.",
    "The killer is wearing dark shoes.",
    "The killer seems nervous.",
    "The killer was spotted in a room.",
    "The killer avoids eye contact.",
    "The killer has suspicious behavior.",
    "A knife was found near the Toilettes.",
    "The killer traveled in 1st class.",
    "The killer knows the train well.",
    "The killer was seen last night.",
    "The killer has a strange accent.",
    "The killer is wearing a hat.",
    "The killer has a missing glove.",
    "The killer was disturbed during the crime.",
    "The killer is among us."
]

# ============= GAME STATE =============
game_state = {
    "phase": "lobby",       # lobby, day, night, voting, end
    "day_number": 0,
    "killer": None,
    "players": {},          # name -> {room, keys, alive, vote, locked, role, answered_ids, conn}
    "night_target": None,   # Room attacked by killer
    "votes": {},            # voter_name -> target_name
    "available_clues": list(CLUES),
    "timer_remaining": 0,
    "phase_timer": None,
}

# Timers (seconds)
TIME_DAY = 90
TIME_VOTING = 30
TIME_NIGHT = 20

# Active connections
clients = {} # name -> conn

def broadcast(msg):
    full_msg = (msg + "\n").encode()
    for name, conn in clients.copy().items():
        try:
            conn.send(full_msg)
        except:
            pass

def send_to(name, msg):
    if name in clients:
        try:
            clients[name].send((msg + "\n").encode())
        except:
            pass

# ============= PHASE LOGIC =============

def start_game():
    if len(game_state["players"]) < 3:
        broadcast("ERROR|Need at least 3 players to start!")
        return

    names = list(game_state["players"].keys())
    game_state["killer"] = random.choice(names)
    
    for name in names:
        if name == game_state["killer"]:
            game_state["players"][name]["role"] = "killer"
        else:
            game_state["players"][name]["role"] = "passenger"
        
        send_to(name, f"ROLE|{game_state['players'][name]['role']}")
    
    game_state["day_number"] = 0
    broadcast("OK|STARTING")
    transition_to_day()

def transition_to_day():
    if game_state["phase"] == "end": return
    game_state["phase"] = "day"
    game_state["day_number"] += 1
    game_state["votes"] = {}
    
    # Daily reset
    for p in game_state["players"].values():
        p["locked"] = False
        p["vote"] = None

    broadcast(f"PHASE|day|{game_state['day_number']}")
    broadcast("INFO|It is DAY! Move around and collect keys.")
    start_phase_timer(TIME_DAY, transition_to_voting)

def transition_to_voting():
    if game_state["phase"] == "end": return
    game_state["phase"] = "voting"
    broadcast("PHASE|voting")
    broadcast("INFO|VOTING Phase! Who is the killer?")
    
    # Send list of survivors for voting
    alive_names = [n for n, p in game_state["players"].items() if p["alive"]]
    broadcast("VOTELIST|" + "|".join(alive_names))
    
    start_phase_timer(TIME_VOTING, process_votes)

def process_votes():
    if game_state["phase"] == "end": return
    
    v_counts = {}
    for target in game_state["votes"].values():
        v_counts[target] = v_counts.get(target, 0) + 1
    
    if not v_counts:
        broadcast("INFO|No one voted. No one is eliminated.")
        transition_to_night()
        return

    # Find max
    max_v = max(v_counts.values())
    candidates = [n for n, v in v_counts.items() if v == max_v]
    
    if len(candidates) > 1:
        broadcast("INFO|Tie vote! No one is eliminated.")
    else:
        eliminated = candidates[0]
        game_state["players"][eliminated]["alive"] = False
        is_killer = (eliminated == game_state["killer"])
        broadcast(f"VOTED_OUT|{eliminated}|{is_killer}")
        
        if is_killer:
            end_game("passengers")
            return

    check_victory()
    if game_state["phase"] != "end":
        transition_to_night()

def transition_to_night():
    if game_state["phase"] == "end": return
    game_state["phase"] = "night"
    game_state["night_target"] = None
    broadcast("PHASE|night")
    broadcast("INFO|Night falls... The killer is about to strike. Passengers, use your keys!")
    
    # Killer sees positions
    killer_name = game_state["killer"]
    if game_state["players"][killer_name]["alive"]:
        p_info = [f"{n}:{p['room']}" for n, p in game_state["players"].items() if p["alive"]]
        send_to(killer_name, "NIGHTINFO|" + "|".join(p_info))
    
    start_phase_timer(TIME_NIGHT, process_night)

def process_night():
    if game_state["phase"] == "end": return
    
    target_room = game_state["night_target"]
    if target_room:
        victims = []
        for name, p in game_state["players"].items():
            if p["alive"] and p["room"] == target_room and name != game_state["killer"]:
                if p["locked"]:
                    send_to(name, "INFO|Your room was locked, you survived!")
                else:
                    p["alive"] = False
                    victims.append(name)
        
        if victims:
            for v in victims:
                broadcast(f"DEATH|{v}|{target_room}")
        else:
            broadcast(f"INFO|The killer attacked the {target_room} but found no one exposed.")
    else:
        broadcast("INFO|The night was quiet... The killer didn't strike.")

    check_victory()
    if game_state["phase"] != "end":
        transition_to_day()

def check_victory():
    # Passengers win if killer is dead (handled in process_votes)
    # Killer wins if only 1 passenger remains
    alive_passengers = [n for n, p in game_state["players"].items() if p["alive"] and p["role"] == "passenger"]
    killer_alive = game_state["players"][game_state["killer"]]["alive"]
    
    if not killer_alive:
        end_game("passengers")
    elif len(alive_passengers) <= 1:
        end_game("killer")

def end_game(winner):
    game_state["phase"] = "end"
    broadcast(f"GAMEOVER|{winner}|{game_state['killer']}")

def start_phase_timer(seconds, callback):
    if game_state["phase_timer"]:
        game_state["phase_timer"].cancel()
    
    game_state["timer_remaining"] = seconds
    
    def tick():
        if game_state["timer_remaining"] > 0:
            broadcast(f"TIMER|{game_state['timer_remaining']}")
            game_state["timer_remaining"] -= 1
            game_state["phase_timer"] = threading.Timer(1.0, tick)
            game_state["phase_timer"].start()
        else:
            callback()
            
    tick()

# ============= COMMAND HANDLING =============

def handle_command(name, data, conn):
    parts = data.strip().split("|")
    cmd = parts[0].upper()
    p = game_state["players"].get(name)

    # Common commands
    if cmd == "CHAT":
        msg = "|".join(parts[1:])
        broadcast(f"CHAT|{name}|{msg}")
    
    elif cmd == "STATUS":
        if p:
            res = f"STATUS|Room:{p['room']}|Keys:{p['keys']}|Phase:{game_state['phase']}|Day:{game_state['day_number']}|Locked:{p['locked']}"
            return res

    elif cmd == "PLAYERS":
        plist = []
        for pn, pd in game_state["players"].items():
            status = "ALIVE" if pd["alive"] else "DEAD"
            plist.append(f"{pn}:{pd['room']}:{status}:{pd['keys']}")
        return "PLAYERLIST|" + "|".join(plist)

    elif cmd == "QUIT":
        return "DISCONNECT"

    # Game commands (if alive)
    if p and not p["alive"] and cmd not in ("CHAT", "STATUS", "PLAYERS"):
        return "ERROR|You are dead. You can only spectate and chat."

    if cmd == "START":
        if game_state["phase"] == "lobby":
            start_game()
        else:
            return "ERROR|Game already started."

    elif cmd == "MOVE":
        if game_state["phase"] not in ("day", "lobby"):
            return "ERROR|You can only move during the day."
        new_room = parts[1] if len(parts) > 1 else ""
        if new_room in ROOMS:
            # Simple move
            p["room"] = new_room
            broadcast_playerlist()
            return f"OK|MOVED|{new_room}"
        else:
            return "ERROR|Invalid room name."

    elif cmd == "QUESTION":
        if game_state["phase"] != "day":
            return "ERROR|Questions only available during day."
        q = random.choice(QUESTIONS)
        return f"QUESTION|{q['id']}|{q['question']}|{' | '.join(q['options'])}"

    elif cmd == "ANSWER":
        # ANSWER|id|choice
        try:
            qid = int(parts[1])
            ans = parts[2].upper()
            q = next((item for item in QUESTIONS if item["id"] == qid), None)
            if q and q["answer"] == ans:
                p["keys"] += 1
                msg = "Correct! You earned 1 KEY."
                if game_state["available_clues"]:
                    clue = random.choice(game_state["available_clues"])
                    msg += f" CLUE: {clue}"
                return f"CORRECT|{msg}"
            else:
                return "WRONG|Wrong answer!"
        except:
            return "ERROR|Format: ANSWER|id|choice"

    elif cmd == "LOCK":
        if game_state["phase"] != "night":
            return "ERROR|Only at night."
        if p["keys"] > 0:
            p["keys"] -= 1
            p["locked"] = True
            return "OK|LOCKED"
        else:
            return "ERROR|Need a KEY to lock your room."

    elif cmd == "VOTE":
        if game_state["phase"] != "voting":
            return "ERROR|Not voting phase."
        target = parts[1] if len(parts) > 1 else ""
        if target in game_state["players"] and game_state["players"][target]["alive"]:
            game_state["votes"][name] = target
            return f"OK|VOTED|{target}"
        else:
            return "ERROR|Invalid vote target."

    elif cmd == "ATTACK":
        if game_state["phase"] != "night":
            return "ERROR|Only at night."
        if p["role"] != "killer":
            return "ERROR|Only the killer can attack."
        target_room = parts[1] if len(parts) > 1 else ""
        if target_room in ROOMS:
            game_state["night_target"] = target_room
            return f"OK|ATTACK|{target_room}"
        else:
            return "ERROR|Invalid room."

    return None

def broadcast_playerlist():
    plist = []
    for pn, pd in game_state["players"].copy().items():
        status = "ALIVE" if pd["alive"] else "DEAD"
        plist.append(f"{pn}:{pd['room']}:{status}:{pd['keys']}")
    broadcast("PLAYERLIST|" + "|".join(plist))

# ============= NETWORK HANDLING =============

def client_thread(conn, addr):
    name = None
    try:
        conn.send("WELCOME|Welcome to Murder on the British Rails (Standard Sockets)\n".encode())
        while True:
            data = conn.recv(1024).decode()
            if not data: break
            
            lines = data.strip().split("\n")
            for line in lines:
                if not line: continue
                
                parts = line.split("|")
                if parts[0] == "JOIN" and not name:
                    name = parts[1]
                    if name in game_state["players"]:
                        conn.send("ERROR|Name taken\n".encode())
                        return
                    game_state["players"][name] = {
                        "room": "Room 1", "keys": 0, "alive": True, "vote": None,
                        "locked": False, "role": "passenger", "answered_ids": [], "conn": conn
                    }
                    clients[name] = conn
                    print(f"[JOIN] {name} ({addr})")
                    conn.send(f"OK|JOINED|{name}\n".encode())
                    broadcast_playerlist()
                else:
                    response = handle_command(name, line, conn)
                    if response == "DISCONNECT":
                        return
                    if response:
                        conn.send((response + "\n").encode())
    except:
        pass
    finally:
        if name:
            print(f"[QUIT] {name}")
            if name in clients: del clients[name]
            if name in game_state["players"]: del game_state["players"][name]
            broadcast_playerlist()
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((IP, PORT))
    server.listen()
    print("=" * 50)
    print("  MURDER ON THE BRITISH RAILS SERVER")
    print(f"  Listening on {IP}:{PORT}")
    print("  Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=client_thread, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nStopping server...")
    finally:
        server.close()

if __name__ == "__main__":
    main()
