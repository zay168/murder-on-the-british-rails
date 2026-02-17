import socket
import threading
import time
import random

SERVER_IP = "127.0.0.1"
PORT = 5000

class SimulatedClient:
    def __init__(self, name):
        self.name = name
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.messages = []
        self.role = None
        self.alive = True
        self.connected = False

    def connect(self):
        try:
            self.sock.connect((SERVER_IP, PORT))
            self.connected = True
            threading.Thread(target=self.receive, daemon=True).start()
            self.send(f"JOIN|{self.name}")
            return True
        except:
            return False

    def send(self, msg):
        if self.connected:
            self.sock.send((msg + "\n").encode())

    def receive(self):
        buf = ""
        while self.connected:
            try:
                data = self.sock.recv(4096).decode()
                if not data: break
                buf += data
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    if line.strip():
                        msg = line.strip()
                        print(f"[{self.name}] RECV: {msg}")
                        self.messages.append(msg)
                        self.process_msg(msg)
            except:
                break

    def process_msg(self, msg):
        parts = msg.split("|")
        if parts[0] == "ROLE":
            self.role = parts[1]
        elif parts[0] == "DEATH" and parts[1] == self.name:
            self.alive = False

    def wait_for(self, prefix, timeout=10):
        start = time.time()
        while time.time() - start < timeout:
            for m in self.messages:
                if m.startswith(prefix):
                    return m
            time.sleep(0.1)
        return None

def test_full_scenario():
    print("--- STARTING SCENARIO TEST ---")
    
    # 1. Connect 3 clients
    c1 = SimulatedClient("Alice")
    c2 = SimulatedClient("Bob")
    c3 = SimulatedClient("Charlie")
    
    clients = [c1, c2, c3]
    for c in clients:
        if not c.connect():
            print(f"FAILED: Could not connect {c.name}")
            return False
        print(f"Connected {c.name}")
    
    time.sleep(1)
    
    # 2. Start game
    print("Starting game...")
    c1.send("START")
    
    # 3. Verify roles
    for c in clients:
        role = c.wait_for("ROLE")
        if not role:
            print(f"FAILED: {c.name} never received a role")
            return False
        print(f"{c.name} is {c.role}")

    # 4. Verify Phase Day
    phase = c1.wait_for("PHASE|day")
    if not phase:
        print("FAILED: Did not enter Day phase")
        return False
    print("Entered Day Phase")

    # 5. Simulate Day Actions (Questions)
    print("Simulating Day actions...")
    c1.send("QUESTION")
    q = c1.wait_for("QUESTION")
    if q:
        print(f"Alice got a question: {q}")
        # Automatically answer (A is usually 1st option, might be wrong but we test format)
        qid = q.split("|")[1]
        c1.send(f"ANSWER|{qid}|A")
    
    # 6. Wait for Voting Phase (shorten timers for test or just wait)
    print("Waiting for Voting Phase (this depends on server TIME_DAY)...")
    v_phase = c1.wait_for("PHASE|voting", timeout=100) # Wait up to 100s
    if not v_phase:
        print("FAILED: Did not enter Voting Phase")
        return False
    print("Entered Voting Phase")

    # 7. Simulate Voting
    print("Simulating votes...")
    # Everyone votes for Bob
    c1.send("VOTE|Bob")
    c2.send("VOTE|Bob")
    c3.send("VOTE|Bob")

    # 8. Verify Result of Vote
    v_out = c1.wait_for("VOTED_OUT|Bob")
    if not v_out:
        print("FAILED: Bob was not voted out")
        return False
    print(f"Bob was voted out: {v_out}")

    # 9. Verify Night Phase or Game Over
    n_phase = c1.wait_for("PHASE|night", timeout=10)
    if not n_phase:
        # Check if Game Over occurred (e.g. killer caught)
        over = c1.wait_for("GAMEOVER")
        if over:
            print(f"Game Over reached (Killer caught?): {over}")
            print("--- SCENARIO TEST PASSED ---")
            for c in clients: c.sock.close()
            return True
        else:
            print("FAILED: Did not enter Night Phase and no Game Over")
            return False
    print("Entered Night Phase")

    # 10. Simulate Night Actions
    # Killer (whoever it is) attacks Room 2
    killer = next(c for c in clients if c.role == "killer")
    other = next(c for c in clients if c.role != "killer" and c.name != "Bob") # Bob is dead
    
    print(f"Killer ({killer.name}) attacks Kitchen")
    killer.send("ATTACK|Kitchen")
    
    # Other passenger moves to Kitchen (exposed)
    print(f"{other.name} moves to Kitchen")
    other.send("MOVE|Kitchen")
    
    # 11. Verify Death
    death = c1.wait_for(f"DEATH|{other.name}|Kitchen", timeout=30)
    if not death:
        # Check if killer wins instead
        over = c1.wait_for("GAMEOVER")
        if over:
            print(f"Game Over reached: {over}")
        else:
            print(f"FAILED: {other.name} did not die and game did not end")
            return False
    else:
        print(f"{other.name} died in Kitchen")

    print("--- SCENARIO TEST PASSED ---")
    for c in clients: c.sock.close()
    return True

if __name__ == "__main__":
    test_full_scenario()
