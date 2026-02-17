# ============================================================
# MURDER ON THE BRITISH RAILS - CONSOLE CLIENT
# Werewolf Edition
# Compatible EduPython (Standard Python only)
# ============================================================

import socket
import threading
import time
import sys

# ============================================================
# CONFIGURATION
# ============================================================
SERVER_IP = "127.0.0.1"
PORT = 5000

ROOMS = ["Room 1", "Room 2", "Toilets", "Kitchen"]

running = True
player_name = ""
current_phase = "lobby"
my_role = "passenger"

# ============================================================
# DISPLAY
# ============================================================

def show_train(current_room=None):
    print("\n" + "=" * 62)
    print("  LOCOMOTIVE  |", end="")
    for r in ROOMS:
        if current_room and r == current_room:
            print(f" [*{r:^10}*] |", end="")
        else:
            print(f" [ {r:^10} ] |", end="")
    print()
    print("  " + "o" * 10 + "  |", end="")
    for _ in ROOMS:
        print("    o    o    |", end="")
    print()
    print("=" * 62)
    if current_room:
        print(f"  You are in: {current_room}")
    print("=" * 62)

def show_menu():
    print("\n" + "-" * 45)
    print("  MENU - MURDER ON THE BRITISH RAILS")
    print("-" * 45)
    print("  1. Move                (MOVE)")
    print("  2. Ask for question    (QUESTION)")
    print("  3. My Status           (STATUS)")
    print("  4. Player List         (PLAYERS)")
    print("  5. Lock Room           (LOCK)")
    print("  6. Vote                (VOTE)")
    if my_role == "killer":
        print("  7. ATTACK              (ATTACK)")
    print("  8. Send Chat           (CHAT)")
    print("  9. Start Game          (START)")
    print("  0. Quit                (QUIT)")
    print("-" * 45)

# ============================================================
# MESSAGE RECEPTION
# ============================================================

def receive_messages(sock):
    global running, current_phase, my_role
    buf = ""
    while running:
        try:
            data = sock.recv(4096).decode()
            if not data:
                break
            buf += data
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                line = line.strip()
                if line:
                    display_message(line)
        except:
            if running:
                break

def display_message(msg):
    global current_phase, my_role
    parts = msg.split("|")
    t = parts[0]

    if t == "WELCOME":
        print(f"\n[WELCOME] {parts[1] if len(parts) > 1 else msg}")

    elif t == "INFO":
        print(f"\n[INFO] {parts[1] if len(parts) > 1 else msg}")

    elif t == "ERROR":
        print(f"\n[ERROR] {parts[1] if len(parts) > 1 else msg}")

    elif t == "ROLE":
        my_role = parts[1] if len(parts) > 1 else "passenger"
        if my_role == "killer":
            print("\n" + "!" * 50)
            print("  YOU ARE THE KILLER!")
            print("  Eliminate passengers discreetly!")
            print("!" * 50)
        else:
            print("\n" + "*" * 50)
            print("  You are a PASSENGER")
            print("  Survive and expose the killer!")
            print("*" * 50)

    elif t == "PHASE":
        phase = parts[1] if len(parts) > 1 else "day"
        current_phase = phase
        if phase == "day":
            day = parts[2] if len(parts) > 2 else "?"
            print(f"\n{'='*50}")
            print(f"  === DAY {day} ===")
            print(f"{'='*50}")
        elif phase == "night":
            print(f"\n{'='*50}")
            print(f"  === NIGHT FALLS ===")
            print(f"{'='*50}")
        elif phase == "voting":
            print(f"\n{'='*50}")
            print(f"  === VOTING PHASE ===")
            print(f"{'='*50}")

    elif t == "TIMER":
        secs = parts[1] if len(parts) > 1 else "?"
        print(f"  [TIMER] {secs} seconds...")

    elif t == "OK":
        if len(parts) > 1:
            print(f"\n[OK] {' | '.join(parts[1:])}")

    elif t == "QUESTION":
        print("\n" + "=" * 50)
        print(f"  QUESTION #{parts[1] if len(parts) > 1 else '?'}")
        print(f"  {parts[2] if len(parts) > 2 else '?'}")
        if len(parts) > 3:
            for opt in parts[3].split(" | "):
                print(f"    {opt}")
        print(f"  Answer with: ANSWER|{parts[1]}|<A/B/C/D>")
        print("=" * 50)

    elif t == "CORRECT":
        print(f"\n[CORRECT] {parts[1] if len(parts) > 1 else 'Correct answer!'}")

    elif t == "WRONG":
        print(f"\n[WRONG] {parts[1] if len(parts) > 1 else 'Wrong answer'}")

    elif t == "PLAYERLIST":
        print("\n  Players:")
        for p in parts[1:]:
            if p:
                info = p.split(":")
                if len(info) >= 4:
                    print(f"    - {info[0]} ({info[1]}) | {info[2]} | {info[3]} key(s)")

    elif t == "VOTELIST":
        print("\n  Living players to vote on:")
        for p in parts[1:]:
            if p: print(f"    - {p}")

    elif t == "NIGHTINFO":
        print("\n  Player positions:")
        for p in parts[1:]:
            if p: print(f"    - {p.replace(':', ' -> ')}")

    elif t == "DEATH":
        victim = parts[1] if len(parts) > 1 else "?"
        room = parts[2] if len(parts) > 2 else "?"
        print(f"\n  [DEATH] {victim} was killed in {room}!")

    elif t == "VOTED_OUT":
        name = parts[1] if len(parts) > 1 else "?"
        was_killer = parts[2] == "True" if len(parts) > 2 else False
        if was_killer:
            print(f"\n  {name} was THE KILLER! Passengers win.")
        else:
            print(f"\n  {name} was innocent...")

    elif t == "GAMEOVER":
        winner = parts[1] if len(parts) > 1 else "?"
        killer = parts[2] if len(parts) > 2 else "?"
        print("\n" + "#" * 50)
        print("  GAME OVER")
        print(f"  The killer was: {killer}")
        print(f"  Victory: {winner.upper()}")
        print("#" * 50)

    elif t == "CHAT":
        sender = parts[1] if len(parts) > 1 else "?"
        msg_text = "|".join(parts[2:])
        print(f"\n  [{sender}] {msg_text}")

    elif t == "STATUS":
        print("\n  Your status:")
        for part in parts[1:]: print(f"    {part}")

    else:
        print(msg)

# ============================================================
# COMMANDS
# ============================================================

def main():
    global running, player_name, SERVER_IP

    print("=" * 55)
    print("  MURDER ON THE BRITISH RAILS")
    print("  Werewolf Edition - Console Client")
    print("=" * 55)

    ip_input = input(f"Server IP [{SERVER_IP}]: ").strip()
    if ip_input: SERVER_IP = ip_input

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((SERVER_IP, PORT))
        print("Connected!")
    except:
        print("[!] Connection error")
        return

    threading.Thread(target=receive_messages, args=(sock,), daemon=True).start()
    time.sleep(0.5)

    player_name = input("\nName: ").strip() or "Detective"
    sock.send(f"JOIN|{player_name}\n".encode())

    while running:
        try:
            show_menu()
            choice = input("\nChoice: ").strip()
            if choice == "1":
                print("\nRooms: " + ", ".join(ROOMS))
                rm = input("Go to: ").strip()
                sock.send(f"MOVE|{rm}\n".encode())
            elif choice == "2":
                sock.send("QUESTION\n".encode())
            elif choice == "3":
                sock.send("STATUS\n".encode())
            elif choice == "4":
                sock.send("PLAYERS\n".encode())
            elif choice == "5":
                sock.send("LOCK\n".encode())
            elif choice == "6":
                target = input("Vote against: ").strip()
                if target: sock.send(f"VOTE|{target}\n".encode())
            elif choice == "7" and my_role == "killer":
                target_rm = input("Attack room: ").strip()
                if target_rm: sock.send(f"ATTACK|{target_rm}\n".encode())
            elif choice == "8":
                msg = input("Message: ").strip()
                if msg: sock.send(f"CHAT|{msg}\n".encode())
            elif choice == "9":
                sock.send("START\n".encode())
            elif choice == "0":
                running = False
            elif "|" in choice:
                sock.send((choice + "\n").encode())

            time.sleep(0.3)
        except KeyboardInterrupt:
            break

    sock.close()

if __name__ == "__main__":
    main()
