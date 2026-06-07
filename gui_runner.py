import tkinter as tk
import json
import os
import time
import psutil
import math

# --- Config Management ---
CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "theme": "cyberpunk",
    "opacity": 0.92,
    "refresh_rate": 1.0,
}

THEMES = {
    "cyberpunk": {
        "bg": "#0F111A",
        "card": "#161925",
        "border": "#282C34",
        "accent1": "#00E5FF",
        "accent2": "#FF007F",
        "accent3": "#7C4DFF",
        "accent4": "#76FF03",
        "text": "#F0F0F5",
        "sub_text": "#8C8FA0",
        "bar_bg": "#212530",
        "danger": "#FF1744",
        "warning": "#FFC107",
    },
    "matrix": {
        "bg": "#050B05",
        "card": "#0A150A",
        "border": "#1B3A1B",
        "accent1": "#33FF33",
        "accent2": "#11AA11",
        "accent3": "#00CC66",
        "accent4": "#66FF99",
        "text": "#33FF33",
        "sub_text": "#228B22",
        "bar_bg": "#0E250E",
        "danger": "#FF3333",
        "warning": "#CCFF00",
    },
    "nordic": {
        "bg": "#2E3440",
        "card": "#3B4252",
        "border": "#4C566A",
        "accent1": "#88C0D0",
        "accent2": "#EBCB8B",
        "accent3": "#A3BE8C",
        "accent4": "#B48EAD",
        "text": "#ECEFF4",
        "sub_text": "#D8DEE9",
        "bar_bg": "#434C5E",
        "danger": "#BF616A",
        "warning": "#EBCB8B",
    },
    "flame": {
        "bg": "#140A0A",
        "card": "#1E0F0F",
        "border": "#421616",
        "accent1": "#FF4500",
        "accent2": "#FF8C00",
        "accent3": "#FFD700",
        "accent4": "#FF6347",
        "text": "#FFE4E1",
        "sub_text": "#FFA07A",
        "bar_bg": "#281212",
        "danger": "#FF0000",
        "warning": "#FFAA00",
    },
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return {**DEFAULT_CONFIG, **json.load(f)}
        except Exception:
            return dict(DEFAULT_CONFIG)
    return dict(DEFAULT_CONFIG)


def save_config(config):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
    except Exception:
        pass


# --- Utility ---
def format_bytes(b):
    """Format bytes into human-readable string."""
    if b < 1024:
        return f"{b} B"
    elif b < 1024 ** 2:
        return f"{b / 1024:.1f} KB"
    elif b < 1024 ** 3:
        return f"{b / 1024**2:.1f} MB"
    else:
        return f"{b / 1024**3:.2f} GB"


def format_uptime(seconds):
    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    mins = int((seconds % 3600) // 60)
    if days > 0:
        return f"{days}d {hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h {mins}m"
    else:
        return f"{mins}m"


# --- Main Widget ---
class SystemMonitorWidget:
    def __init__(self, root):
        self.root = root
        self.config = load_config()
        self.theme_name = self.config["theme"]
        self.theme = THEMES.get(self.theme_name, THEMES["cyberpunk"])

        self.width = 420
        self.height = 520
        self.is_settings_mode = False

        # Window
        self.root.geometry(f"{self.width}x{self.height}+80+60")
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.attributes("-alpha", self.config["opacity"])

        self.transparency_key = "#010101"
        self.root.config(bg=self.transparency_key)
        self.root.wm_attributes("-transparentcolor", self.transparency_key)

        self.canvas = tk.Canvas(
            root,
            width=self.width,
            height=self.height,
            bg=self.transparency_key,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.drag_window)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        # --- Stats History (for mini-graphs) ---
        self.cpu_history = [0] * 40
        self.ram_history = [0] * 40
        self.net_sent_prev = psutil.net_io_counters().bytes_sent
        self.net_recv_prev = psutil.net_io_counters().bytes_recv
        self.net_send_speed = 0
        self.net_recv_speed = 0
        self.disk_read_prev = psutil.disk_io_counters().read_bytes
        self.disk_write_prev = psutil.disk_io_counters().write_bytes
        self.disk_read_speed = 0
        self.disk_write_speed = 0

        # Settings buttons
        self.theme_buttons = {}
        self.opacity_buttons = {}
        self.back_button = (0, 0, 0, 0)

        self.draw_ui()
        self.update_loop()

    # --- Drawing Helpers ---
    def draw_rounded_rect(self, x0, y0, x1, y1, r, fill, outline=""):
        """Draw a rounded rectangle on the canvas."""
        self.canvas.create_arc(x0, y0, x0 + r * 2, y0 + r * 2, start=90, extent=90, fill=fill, outline=outline)
        self.canvas.create_arc(x1 - r * 2, y0, x1, y0 + r * 2, start=0, extent=90, fill=fill, outline=outline)
        self.canvas.create_arc(x0, y1 - r * 2, x0 + r * 2, y1, start=180, extent=90, fill=fill, outline=outline)
        self.canvas.create_arc(x1 - r * 2, y1 - r * 2, x1, y1, start=270, extent=90, fill=fill, outline=outline)
        self.canvas.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline="")
        self.canvas.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, outline="")

    def draw_progress_bar(self, x, y, w, h, percent, color, label_left="", label_right=""):
        t = self.theme
        # Background bar
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=t["bar_bg"], outline="")
        # Filled portion
        fill_w = max(0, min(w, int(w * percent / 100.0)))
        if fill_w > 0:
            self.canvas.create_rectangle(x, y, x + fill_w, y + h, fill=color, outline="")
        # Labels
        if label_left:
            self.canvas.create_text(x, y - 4, text=label_left, fill=t["sub_text"], font=("Segoe UI", 8), anchor="sw")
        if label_right:
            self.canvas.create_text(x + w, y - 4, text=label_right, fill=t["text"], font=("Segoe UI", 8, "bold"), anchor="se")

    def draw_mini_graph(self, x, y, w, h, data, color):
        t = self.theme
        # Background
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=t["bar_bg"], outline=t["border"])
        # Plot line
        if len(data) < 2:
            return
        max_val = max(max(data), 1)
        points = []
        step = w / (len(data) - 1)
        for i, val in enumerate(data):
            px = x + i * step
            py = y + h - (val / max_val) * (h - 4) - 2
            points.append((px, py))
        # Fill area under graph
        fill_points = [(x, y + h)] + points + [(x + w, y + h)]
        # Translucent fill - we draw it as a polygon
        self.canvas.create_polygon(fill_points, fill=color, outline="", stipple="gray25")
        # Draw the line on top
        for i in range(len(points) - 1):
            self.canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill=color, width=1)

    def draw_ring_gauge(self, cx, cy, radius, thickness, percent, color, label, value_text):
        t = self.theme
        r = radius
        # Background ring
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=t["bar_bg"], width=thickness)
        # Active arc
        angle = percent * 3.6
        if angle > 0:
            self.canvas.create_arc(
                cx - r, cy - r, cx + r, cy + r,
                start=90, extent=-angle, outline=color, width=thickness, style="arc"
            )
        # Center text
        self.canvas.create_text(cx, cy - 6, text=value_text, fill=t["text"], font=("Segoe UI", 11, "bold"))
        self.canvas.create_text(cx, cy + 10, text=label, fill=t["sub_text"], font=("Segoe UI", 7))

    # --- Event Handlers ---
    def on_click(self, event):
        x, y = event.x, event.y
        self.drag_x = x
        self.drag_y = y

        # Gear icon
        if self.width - 40 <= x <= self.width - 10 and 10 <= y <= 35:
            self.is_settings_mode = not self.is_settings_mode
            self.draw_ui()
            return

        # Close button
        if self.width - 70 <= x <= self.width - 45 and 10 <= y <= 35:
            self.root.destroy()
            return

        if self.is_settings_mode:
            for name, bbox in self.theme_buttons.items():
                x0, y0, x1, y1 = bbox
                if x0 <= x <= x1 and y0 <= y <= y1:
                    self.config["theme"] = name
                    self.theme_name = name
                    self.theme = THEMES[name]
                    save_config(self.config)
                    self.draw_ui()
                    return

            for val, bbox in self.opacity_buttons.items():
                x0, y0, x1, y1 = bbox
                if x0 <= x <= x1 and y0 <= y <= y1:
                    self.config["opacity"] = val
                    save_config(self.config)
                    self.root.attributes("-alpha", val)
                    self.draw_ui()
                    return

            x0, y0, x1, y1 = self.back_button
            if x0 <= x <= x1 and y0 <= y <= y1:
                self.is_settings_mode = False
                self.draw_ui()
                return

    def drag_window(self, event):
        if self.is_settings_mode and event.y > 50:
            return
        dx = event.x - self.drag_x
        dy = event.y - self.drag_y
        nx = self.root.winfo_x() + dx
        ny = self.root.winfo_y() + dy
        self.root.geometry(f"+{nx}+{ny}")

    # --- Draw UI ---
    def draw_ui(self):
        self.canvas.delete("all")
        t = self.theme

        # Main card background
        self.draw_rounded_rect(0, 0, self.width, self.height, 14, t["bg"], t["border"])

        # Header bar
        self.canvas.create_text(16, 20, text="⚡ SYSTEM MONITOR", fill=t["accent1"], font=("Segoe UI", 10, "bold"), anchor="w")

        # Close button [X]
        self.canvas.create_text(self.width - 55, 20, text="✕", fill=t["sub_text"], font=("Segoe UI", 12), anchor="center")
        # Gear icon
        gear = "✕" if self.is_settings_mode else "⚙"
        self.canvas.create_text(self.width - 25, 20, text=gear, fill=t["text"], font=("Segoe UI", 12), anchor="center")

        if self.is_settings_mode:
            self.draw_settings()
        else:
            self.draw_stats()

    def draw_stats(self):
        t = self.theme

        # Read real system stats
        cpu_percent = psutil.cpu_percent(interval=0)
        cpu_freq = psutil.cpu_freq()
        cpu_count_phys = psutil.cpu_count(logical=False)
        cpu_count_log = psutil.cpu_count()
        per_cpu = psutil.cpu_percent(interval=0, percpu=True)

        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("C:/")

        net = psutil.net_io_counters()
        disk_io = psutil.disk_io_counters()

        uptime_sec = time.time() - psutil.boot_time()
        process_count = len(psutil.pids())

        # Update histories
        self.cpu_history.append(cpu_percent)
        self.cpu_history = self.cpu_history[-40:]
        self.ram_history.append(mem.percent)
        self.ram_history = self.ram_history[-40:]

        # Network speed
        self.net_send_speed = net.bytes_sent - self.net_sent_prev
        self.net_recv_speed = net.bytes_recv - self.net_recv_prev
        self.net_sent_prev = net.bytes_sent
        self.net_recv_prev = net.bytes_recv

        # Disk speed
        self.disk_read_speed = disk_io.read_bytes - self.disk_read_prev
        self.disk_write_speed = disk_io.write_bytes - self.disk_write_prev
        self.disk_read_prev = disk_io.read_bytes
        self.disk_write_prev = disk_io.write_bytes

        y = 42

        # ═══════════════════════════════════════
        # Section: CPU & RAM Rings
        # ═══════════════════════════════════════
        self.draw_ring_gauge(80, y + 50, 36, 7, cpu_percent, t["accent1"], "CPU", f"{cpu_percent:.0f}%")
        self.draw_ring_gauge(210, y + 50, 36, 7, mem.percent, t["accent2"], "RAM", f"{mem.percent:.0f}%")
        self.draw_ring_gauge(340, y + 50, 36, 7, disk.percent, t["accent3"], "DISK", f"{disk.percent:.0f}%")

        y += 100

        # Separator
        self.canvas.create_line(16, y, self.width - 16, y, fill=t["border"])
        y += 8

        # ═══════════════════════════════════════
        # Section: CPU Details + Mini Graph
        # ═══════════════════════════════════════
        self.canvas.create_text(16, y, text="CPU", fill=t["accent1"], font=("Segoe UI", 9, "bold"), anchor="nw")
        freq_text = f"{cpu_freq.current:.0f} MHz" if cpu_freq else "N/A"
        self.canvas.create_text(self.width - 16, y, text=freq_text, fill=t["text"], font=("Segoe UI", 8, "bold"), anchor="ne")
        y += 16

        self.draw_mini_graph(16, y, self.width - 32, 40, self.cpu_history, t["accent1"])
        y += 44

        # Per-core bars
        cores_per_row = min(cpu_count_log, 6)
        bar_w = (self.width - 32 - (cores_per_row - 1) * 4) // cores_per_row
        for i, cp in enumerate(per_cpu[:12]):
            col = i % cores_per_row
            row = i // cores_per_row
            bx = 16 + col * (bar_w + 4)
            by = y + row * 10
            # tiny bar
            self.canvas.create_rectangle(bx, by, bx + bar_w, by + 6, fill=t["bar_bg"], outline="")
            fw = max(0, int(bar_w * cp / 100.0))
            if fw > 0:
                self.canvas.create_rectangle(bx, by, bx + fw, by + 6, fill=t["accent1"], outline="")

        core_rows = max(1, (len(per_cpu[:12]) + cores_per_row - 1) // cores_per_row)
        y += core_rows * 10 + 4

        # CPU info line
        self.canvas.create_text(16, y, text=f"Cores: {cpu_count_phys}P / {cpu_count_log}L", fill=t["sub_text"], font=("Segoe UI", 7), anchor="nw")
        self.canvas.create_text(self.width - 16, y, text=f"Processes: {process_count}", fill=t["sub_text"], font=("Segoe UI", 7), anchor="ne")
        y += 14

        # Separator
        self.canvas.create_line(16, y, self.width - 16, y, fill=t["border"])
        y += 8

        # ═══════════════════════════════════════
        # Section: RAM Details + Mini Graph
        # ═══════════════════════════════════════
        self.canvas.create_text(16, y, text="MEMORY", fill=t["accent2"], font=("Segoe UI", 9, "bold"), anchor="nw")
        ram_text = f"{mem.used / 1024**3:.1f} / {mem.total / 1024**3:.1f} GB"
        self.canvas.create_text(self.width - 16, y, text=ram_text, fill=t["text"], font=("Segoe UI", 8, "bold"), anchor="ne")
        y += 16

        self.draw_mini_graph(16, y, self.width - 32, 35, self.ram_history, t["accent2"])
        y += 39

        # RAM bar
        self.draw_progress_bar(16, y, self.width - 32, 8, mem.percent, t["accent2"])
        y += 16

        # Separator
        self.canvas.create_line(16, y, self.width - 16, y, fill=t["border"])
        y += 8

        # ═══════════════════════════════════════
        # Section: Disk
        # ═══════════════════════════════════════
        self.canvas.create_text(16, y, text="DISK (C:)", fill=t["accent3"], font=("Segoe UI", 9, "bold"), anchor="nw")
        disk_text = f"{disk.used / 1024**3:.0f} / {disk.total / 1024**3:.0f} GB"
        self.canvas.create_text(self.width - 16, y, text=disk_text, fill=t["text"], font=("Segoe UI", 8, "bold"), anchor="ne")
        y += 16

        self.draw_progress_bar(16, y, self.width - 32, 8, disk.percent, t["accent3"])
        y += 14

        self.canvas.create_text(16, y, text=f"R: {format_bytes(self.disk_read_speed)}/s", fill=t["sub_text"], font=("Segoe UI", 7), anchor="nw")
        self.canvas.create_text(self.width - 16, y, text=f"W: {format_bytes(self.disk_write_speed)}/s", fill=t["sub_text"], font=("Segoe UI", 7), anchor="ne")
        y += 14

        # Separator
        self.canvas.create_line(16, y, self.width - 16, y, fill=t["border"])
        y += 8

        # ═══════════════════════════════════════
        # Section: Network
        # ═══════════════════════════════════════
        self.canvas.create_text(16, y, text="NETWORK", fill=t["accent4"], font=("Segoe UI", 9, "bold"), anchor="nw")
        y += 16
        self.canvas.create_text(16, y, text=f"↑ Send: {format_bytes(self.net_send_speed)}/s", fill=t["sub_text"], font=("Segoe UI", 8), anchor="nw")
        self.canvas.create_text(self.width - 16, y, text=f"↓ Recv: {format_bytes(self.net_recv_speed)}/s", fill=t["sub_text"], font=("Segoe UI", 8), anchor="ne")
        y += 14
        self.canvas.create_text(16, y, text=f"Total Sent: {format_bytes(net.bytes_sent)}", fill=t["sub_text"], font=("Segoe UI", 7), anchor="nw")
        self.canvas.create_text(self.width - 16, y, text=f"Total Recv: {format_bytes(net.bytes_recv)}", fill=t["sub_text"], font=("Segoe UI", 7), anchor="ne")
        y += 14

        # Separator
        self.canvas.create_line(16, y, self.width - 16, y, fill=t["border"])
        y += 8

        # ═══════════════════════════════════════
        # Section: System Info Footer
        # ═══════════════════════════════════════
        self.canvas.create_text(16, y, text=f"Uptime: {format_uptime(uptime_sec)}", fill=t["sub_text"], font=("Segoe UI", 8), anchor="nw")
        self.canvas.create_text(self.width - 16, y, text=f"PID Count: {process_count}", fill=t["sub_text"], font=("Segoe UI", 8), anchor="ne")

    def draw_settings(self):
        t = self.theme
        y_start = 50

        self.canvas.create_text(self.width // 2, y_start, text="SETTINGS", fill=t["text"], font=("Segoe UI", 11, "bold"))
        y_start += 30

        # --- Theme Presets ---
        self.canvas.create_text(self.width // 2, y_start, text="THEME PRESETS", fill=t["sub_text"], font=("Segoe UI", 9))
        y_start += 20

        names = list(THEMES.keys())
        self.theme_buttons = {}
        cols = 2
        btn_w = 150
        btn_h = 36
        gap = 10
        for i, name in enumerate(names):
            col = i % cols
            row = i // cols
            x0 = (self.width - cols * btn_w - (cols - 1) * gap) // 2 + col * (btn_w + gap)
            y0 = y_start + row * (btn_h + gap)
            x1 = x0 + btn_w
            y1 = y0 + btn_h
            self.theme_buttons[name] = (x0, y0, x1, y1)

            active = self.config["theme"] == name
            btn_bg = t["accent1"] if active else t["card"]
            btn_fg = t["bg"] if active else t["sub_text"]
            btn_outline = t["accent1"] if active else t["border"]

            self.draw_rounded_rect(x0, y0, x1, y1, 6, btn_bg, btn_outline)
            
            # Theme color preview dots
            th = THEMES[name]
            dot_y = (y0 + y1) // 2
            self.canvas.create_oval(x0 + 12, dot_y - 4, x0 + 20, dot_y + 4, fill=th["accent1"], outline="")
            self.canvas.create_oval(x0 + 24, dot_y - 4, x0 + 32, dot_y + 4, fill=th["accent2"], outline="")
            
            self.canvas.create_text(x0 + 40, (y0 + y1) // 2, text=name.upper(), fill=btn_fg, font=("Segoe UI", 8, "bold"), anchor="w")

        y_start += (len(names) + 1) // cols * (btn_h + gap) + 10

        # --- Opacity ---
        self.canvas.create_text(self.width // 2, y_start, text="OPACITY LEVEL", fill=t["sub_text"], font=("Segoe UI", 9))
        y_start += 20

        opacities = [0.5, 0.7, 0.85, 1.0]
        op_btn_w = 70
        op_btn_h = 30
        self.opacity_buttons = {}
        total_w = len(opacities) * op_btn_w + (len(opacities) - 1) * 8
        start_x = (self.width - total_w) // 2
        for i, val in enumerate(opacities):
            x0 = start_x + i * (op_btn_w + 8)
            y0 = y_start
            x1 = x0 + op_btn_w
            y1 = y0 + op_btn_h
            self.opacity_buttons[val] = (x0, y0, x1, y1)

            active = abs(self.config["opacity"] - val) < 0.02
            btn_bg = t["accent2"] if active else t["card"]
            btn_fg = t["bg"] if active else t["sub_text"]
            btn_outline = t["accent2"] if active else t["border"]

            self.draw_rounded_rect(x0, y0, x1, y1, 6, btn_bg, btn_outline)
            self.canvas.create_text((x0 + x1) // 2, (y0 + y1) // 2, text=f"{int(val * 100)}%", fill=btn_fg, font=("Segoe UI", 8, "bold"))

        y_start += op_btn_h + 30

        # --- Apply/Back Button ---
        bw = 140
        bh = 36
        bx0 = (self.width - bw) // 2
        by0 = y_start
        bx1 = bx0 + bw
        by1 = by0 + bh
        self.back_button = (bx0, by0, bx1, by1)
        self.draw_rounded_rect(bx0, by0, bx1, by1, 8, t["accent1"], t["accent1"])
        self.canvas.create_text((bx0 + bx1) // 2, (by0 + by1) // 2, text="✓  APPLY", fill=t["bg"], font=("Segoe UI", 10, "bold"))

    # --- Update Loop ---
    def update_loop(self):
        if not self.is_settings_mode:
            self.draw_ui()
        refresh_ms = int(self.config.get("refresh_rate", 1.0) * 1000)
        self.root.after(refresh_ms, self.update_loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = SystemMonitorWidget(root)
    root.mainloop()
