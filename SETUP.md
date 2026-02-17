# ⚙️ Setup Guide — Murder on the British Rails

## 🐍 Python Environment

This project is designed for **EduPython**, the Python distribution used in French schools. EduPython bundles Python but **hides it** behind its own IDE, so you won't find `python` in your PATH by default.

### Finding Python on an EduPython Machine

EduPython installs Python in a **non-standard location**. Common paths:

| Distribution                | Typical Python Path                                                                               |
| --------------------------- | ------------------------------------------------------------------------------------------------- |
| **EduPython**               | `C:\EduPython\python.exe` or `C:\Program Files\EduPython\App\python.exe`                          |
| **Anaconda** (if installed) | `C:\Applications\Anaconda3\python.exe` or `C:\Users\<USER>\Anaconda3\python.exe`                  |
| **Standard Python**         | `C:\Python3xx\python.exe` or `C:\Users\<USER>\AppData\Local\Programs\Python\Python3xx\python.exe` |

> **⚠️ IMPORTANT**: On school computers, `python` and `pip` are usually **NOT in the system PATH**. You need to use the **full absolute path** to `python.exe`.

### How to Find Python on a New Machine

Open a terminal (PowerShell or CMD) and try:

```powershell
# Try the standard command first
python --version

# If that doesn't work, search for python.exe
where.exe /R C:\ python.exe 2>$null

# Or search common locations
dir "C:\EduPython\python.exe" 2>$null
dir "C:\Applications\Anaconda3\python.exe" 2>$null
dir "C:\Program Files\EduPython\*python.exe" /s 2>$null
```

Once you find the path, update the `.bat` files accordingly.

---

## 🚀 Launcher Scripts (.bat files)

The `.bat` launchers use a **hardcoded path** to the Python executable. **You must update this path** on each new machine.

### `lancer_serveur.bat`

```bat
@echo off
C:\Applications\Anaconda3\python.exe server.py
pause
```

### `lancer_client.bat`

```bat
@echo off
C:\Applications\Anaconda3\python.exe client_gui.py
pause
```

**To adapt to a new machine**, replace `C:\Applications\Anaconda3\python.exe` with the correct path found above. For example:

- EduPython: `C:\EduPython\python.exe`
- Standard: `python` (if in PATH)

---

## 📦 Dependencies

**NONE.** This project uses only Python standard libraries:

- `socket` — TCP networking
- `threading` — concurrent connections
- `tkinter` — GUI (included with Python)
- `random`, `time` — utilities

No `pip install` needed. No virtual environment needed. This is intentional for EduPython compatibility.

---

## 🖥️ Running on a New Computer

### 1. Clone the repo

```bash
git clone https://github.com/zay168/murder-on-the-british-rails.git
cd murder-on-the-british-rails
```

### 2. Find your Python path

See the section above.

### 3. Update the .bat files

Edit `lancer_serveur.bat` and `lancer_client.bat` with the correct Python path.

### 4. Launch

- **Server**: Double-click `lancer_serveur.bat` (or run `python server.py`)
- **Client GUI**: Double-click `lancer_client.bat` (or run `python client_gui.py`)
- **Client Console**: Run `python client.py` in a terminal

### 5. Networking

- **Same machine**: Use IP `127.0.0.1` (default)
- **Same network (LAN)**: Use the server machine's local IP (find it with `ipconfig` → look for `IPv4 Address`, usually `192.168.x.x`)
- **Different networks**: Not possible without port forwarding or a cloud server

---

## 🔧 Troubleshooting

| Problem                        | Solution                                                                                                                         |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| `python is not recognized`     | Use the full path to `python.exe` (see above)                                                                                    |
| `No module named tkinter`      | Your Python installation is missing tkinter. Reinstall Python with tkinter support, or use EduPython/Anaconda which includes it. |
| `WinError 10048` (port in use) | Another instance of the server is running. Close it or change `PORT` in `server.py`.                                             |
| `Connection refused` on client | Make sure the server is running first. Check the IP address.                                                                     |
| Firewall blocks connection     | Allow Python through Windows Firewall (may need admin).                                                                          |

---

## 📁 Project Structure

```
murder-on-the-british-rails/
├── server.py          # Game server (run this first)
├── client_gui.py      # Graphical client (tkinter, Oregon Trail aesthetic)
├── client.py          # Console client (terminal-based)
├── test_scenario.py   # Automated game scenario test
├── test_stress.py     # Connection stress test (20 clients)
├── lancer_serveur.bat # Server launcher (update Python path!)
├── lancer_client.bat  # Client launcher (update Python path!)
├── README.md          # Game rules and overview
├── SETUP.md           # This file
└── .gitignore
```

---

## 🎓 For the Teacher

> This project uses **raw TCP sockets** (`socket` module) for client-server communication. No external frameworks or packages are used. The entire project runs on standard Python libraries included with EduPython. The `.bat` files use absolute paths to the Python executable because EduPython does not add Python to the system PATH.
