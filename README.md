# 🖥️ SysMonitor — Real-Time Desktop System Monitor

A sleek, transparent, customizable desktop widget that displays **real-time system stats** — CPU, RAM, Disk, and Network — right on your desktop. Built in **C** (Linux/Raylib) and **Python** (Windows/Tkinter).

![System Monitor Widget](screenshots/preview.png)

---

## ✨ Features

- **Real-Time Monitoring** — CPU %, RAM usage, Disk I/O, Network speeds, Uptime, Process count
- **Per-Core CPU Bars** — Visual breakdown of each CPU core's usage
- **Live Mini Graphs** — Sparkline history graphs for CPU and RAM
- **4 Built-in Themes** — Cyberpunk, Matrix, Nordic, Flame
- **Adjustable Opacity** — 50%, 70%, 85%, or 100%
- **Borderless & Transparent** — Floats on top of all windows like a desktop widget
- **Draggable** — Click and drag to reposition anywhere on your screen
- **Persistent Settings** — Your theme and opacity choices are saved to `config.json`

---

## 🎨 Themes

| Cyberpunk | Matrix | Nordic | Flame |
|-----------|--------|--------|-------|
| Neon Cyan + Magenta | Retro Green | Ice Blue + Sand | Orange + Crimson |

---

## 🚀 Quick Start

### Windows (Python)

**Requirements:** Python 3.x

```bash
# Install dependency
pip install psutil

# Run the widget
python gui_runner.py
```

### Linux (C + Raylib)

**Requirements:** GCC, Raylib

```bash
# Install Raylib
sudo apt update
sudo apt install libraylib-dev

# Compile
make clean && make

# Run
./sysmon
```

---

## 🎮 Controls

| Action | How |
|--------|-----|
| Open Settings | Click the ⚙ gear icon (top right) |
| Close Widget | Click ✕ or press `ESC` |
| Move Widget | Click & drag anywhere |
| Change Theme | Settings → Click a theme preset |
| Change Opacity | Settings → Click an opacity level |

---

## 📁 Project Structure

```
SysMonitor/
├── main.c          # C entry point (Linux/Raylib GUI)
├── cpu.h / cpu.c   # CPU stats reader (/proc/stat)
├── memory.h / .c   # Memory stats reader (/proc/meminfo)
├── gui_runner.py   # Python widget (Windows, real system stats)
├── config.json     # Saved user preferences (theme, opacity)
├── Makefile        # Build system for Linux
└── README.md       # This file
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Linux GUI | C + Raylib |
| Windows GUI | Python + Tkinter |
| System Stats (Windows) | psutil |
| System Stats (Linux) | /proc filesystem |
| Config Storage | JSON |

---

## 📊 Monitored Metrics

- **CPU** — Usage %, frequency (MHz), per-core breakdown
- **RAM** — Used/Total (GB), usage %
- **Disk** — Used/Total (GB), read/write speeds
- **Network** — Upload/Download speeds, total transferred
- **System** — Uptime, process count

---

## 🔮 Future Roadmap

- [ ] GPU monitoring (NVIDIA/AMD)
- [ ] CPU Temperature
- [ ] Battery status (laptops)
- [ ] Multi-disk support (C:, D:, E:)
- [ ] Custom color picker
- [ ] System tray integration

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙌 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

---

Made with ❤️ and C
