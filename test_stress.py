import socket
import time
import threading

SERVER_IP = "127.0.0.1"
PORT = 5000

def client_session(id):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, PORT))
        s.send(f"JOIN|Bot_{id}\n".encode())
        time.sleep(1)
        # Random chat
        s.send(f"CHAT|I am Bot_{id} and I am testing connection!\n".encode())
        time.sleep(random.uniform(0.5, 2.0))
        s.close()
    except Exception as e:
        pass

import random

def test_stress_connections(count=20):
    print(f"--- STARTING STRESS TEST ({count} connections) ---")
    threads = []
    for i in range(count):
        t = threading.Thread(target=client_session, args=(i,))
        threads.append(t)
        t.start()
        time.sleep(0.1) # Rapid fire but with a tiny gap
    
    for t in threads:
        t.join()
    print("--- STRESS TEST COMPLETED ---")

if __name__ == "__main__":
    test_stress_connections()
