# 🚂 Murder on the British Rails — Werewolf Edition

## Client-Server Multiplayer Game

**Class Project - Compatible with EduPython**

---

## 📖 Description

A multiplayer board game of the **Werewolf** type set on a British train, inspired by "Murder on the Orient Express". One player is secretly the **killer**; the others are **passengers** who must unmask them before being eliminated.

### Features

- 3 to 10 players (local network)
- Automatic **day/night** cycle with countdown
- **Key** system: answer quizzes to protect your room
- **Vote** to eliminate a suspect during the day
- **Pixel-art** graphical interface (Oregon Trail style)
- 100% standard Python (EduPython compatible)

---

## 🛠️ Files

```
JEU/
├── server.py          # Server (game logic)
├── client_gui.py      # Graphical Client (tkinter)
├── client.py          # Console Client (terminal)
├── lancer_serveur.bat # Quick server launcher
├── lancer_client.bat  # Quick client launcher
└── README.md          # This file
```

---

## 🚀 Launching (No Admin Rights Needed)

### 1. Start the Server

Double-click `lancer_serveur.bat`.
Note the displayed IP address (e.g., `192.168.1.10`).

### 2. Connect Clients

On each player's PC, double-click `lancer_client.bat`.
Enter the server IP and your name.

### 3. Start the Game

Once at least 3 players are connected, one player clicks **"START GAME"**.

---

## 🎮 Game Rules

### Roles

- **Passenger**: Survive and unmask the killer by voting.
- **Killer**: Eliminate all passengers without getting caught.

### Gameplay

1. **DAY (90s)**: Move between rooms. Answer questions to earn **keys**. Talk via chat.
2. **VOTING (30s)**: Vote to eliminate the most suspicious player. If the killer is eliminated, the passengers win!
3. **NIGHT (20s)**: The killer chooses a room to attack. Passengers can **Lock** their room if they have a key (1 key = 1 night of protection).

### Rooms (from drawing)

`[LOCOMOTIVE]` ← `[Room 1]` ↔ `[Room 2]` ↔ `[Toilets]` ↔ `[Kitchen]`

---

## 📝 Commands (Console)

- `MOVE|Room` : Move to a room
- `QUESTION` : Get a quiz question
- `ANSWER|id|letter` : Answer quiz (A, B, C, or D)
- `LOCK` : Lock the room (at night, costs 1 key)
- `VOTE|name` : Vote against someone
- `ATTACK|room` : Attack a room (killer only)
- `CHAT|message` : Talk to others
- `QUIT` : Quit the game

---

## 🎓 Note for Oral Presentation

> "Our application uses a client-server architecture based on TCP sockets. The central server manages all logic (phases, roles, inventories) to prevent cheating. The graphical interface was designed with tkinter following a retro pixel-art aesthetic. The project is fully compatible with EduPython as it only uses standard Python libraries."

---

**Good luck, detective! 🧐🚂**
