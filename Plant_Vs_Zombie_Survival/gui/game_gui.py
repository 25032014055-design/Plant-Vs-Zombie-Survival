import tkinter as tk
from tkinter import messagebox, simpledialog
import random

from models.plant import Shooter, SunFlower, Wall, Torchwood, Jalapeno
from models.zombie import BasicZombie
from models.utils.sound import SoundSystem
from models.utils.high_score import HighScoreManager
from gui.character_renderer import draw_plant, draw_zombie, draw_seed_icon


class PvZGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Plant Vs Zombie Survival")

        # Aktifkan tombol Maximize (kotak) & atur ukuran minimal jendela
        self.root.resizable(True, True)
        self.root.minsize(840, 480)

        # Konfigurasi Ukuran Dasar Arena (Area Rumah + 5 Baris x 9 Kolom Rumput)
        self.rows = 5
        self.cols = 9
        self.base_cell_size = 80
        self.house_width = 130  # Lebar area rumah & tempat parkir mesin pemotong rumput di kiri
        self.base_width = self.house_width + (self.cols * self.base_cell_size)
        self.base_height = self.rows * self.base_cell_size

        self.cell_size = self.base_cell_size
        self.width = self.base_width
        self.height = self.base_height
        self.scale_x = 1.0
        self.scale_y = 1.0

        # Inisialisasi Sistem Suara & Pengelola Rekor Skor
        self.sound = SoundSystem()
        self.sound.stop_bgm()
        self.highscore_mgr = HighScoreManager(max_entries=5)

        # ID Pemain selalu diawali kosong agar setiap pemain mengisi namanya sendiri
        self.id_player = ""
        self.player_id_var = tk.StringVar(value="")

        # Status Permainan, Skor & Statistik Rinci Riwayat Bermain
        self.sun_points = 100
        self.score = 0
        self.zombies_killed = 0
        self.small_killed = 0     # Zombie Kecil (Lv.1)
        self.medium_killed = 0    # Zombie Sedang [M] (Lv.2)
        self.large_killed = 0     # Zombie Besar [XL] (Lv.3+)

        self.plant_counts = {
            "SunFlower": 0,
            "Peashooter": 0,
            "Wall-nut": 0,
            "Torchwood": 0,
            "Jalapeno": 0,
        }
        self.shovel_count = 0
        self.action_logs = []
        self.session_histories = []

        self.selected_plant = "Peashooter"
        self.shovel_mode = False
        self.is_running = False
        self.is_paused = False
        self.tick_count = 0

        # Penyimpanan Objek Aktif & Container Layar
        self.plants = []
        self.zombies = []
        self.projectiles = []
        self.fire_effects = []
        self.lawnmowers = []
        self.seed_cards = {}
        self.shovel_card = None
        self.pause_overlay = None
        self.main_container = None

        self.root.protocol("WM_DELETE_WINDOW", self._quit_game)
        self.root.bind("<Escape>", lambda e: self._handle_escape())
        self.show_main_menu()

    def _clear_screen(self):
        if self.main_container:
            self.main_container.destroy()
            self.main_container = None
        self.seed_cards.clear()
        self.shovel_card = None
        self.pause_overlay = None

    def _handle_escape(self):
        if self.shovel_mode:
            self.shovel_mode = False
            self._refresh_seed_cards()
            self._refresh_shovel_card()
            self.status_label.config(text=f"Pilih: {self.selected_plant}")
            return
        self._toggle_pause()

    def _get_formatted_elapsed_time(self):
        total_seconds = self.tick_count // 10
        mins = total_seconds // 60
        secs = total_seconds % 60
        return f"{mins:02d}:{secs:02d}"

    def _record_action_log(self, action_type, detail):
        """Mencatat setiap aksi penanaman maupun pencabutan tanaman dengan stempel waktu."""
        time_str = self._get_formatted_elapsed_time()
        self.action_logs.append(f"[{time_str}] {action_type}: {detail}")

    # ==========================================================
    # HALAMAN UTAMA (MAIN MENU - RESPONSIF SAAT LAYAR DIPERBESAR)
    # ==========================================================
    def show_main_menu(self):
        self.is_running = False
        self.is_paused = False
        self.shovel_mode = False
        self.sound.stop_bgm()

        self.id_player = ""
        self.player_id_var.set("")

        self._clear_screen()

        self.main_container = tk.Frame(self.root, bg="#2E1B16")
        self.main_container.pack(fill=tk.BOTH, expand=True)

        menu_canvas = tk.Canvas(
            self.main_container,
            width=self.base_width,
            height=self.base_height + 78,
            bg="#33691E",
            highlightthickness=0
        )
        menu_canvas.pack(fill=tk.BOTH, expand=True)

        panel = tk.Frame(
            menu_canvas, bg="#3E2723", bd=4, relief=tk.RIDGE, padx=28, pady=16
        )

        tk.Label(
            panel, text="Masukkan Nama Pemain (id_player):",
            font=("Arial", 10, "bold"), fg="#FFD54F", bg="#3E2723"
        ).pack(pady=(0, 3))

        tk.Label(
            panel, text="(Wajib diisi sebelum mulai bermain)",
            font=("Arial", 8), fg="#D7CCC8", bg="#3E2723"
        ).pack(pady=(0, 6))

        id_entry = tk.Entry(
            panel, textvariable=self.player_id_var,
            font=("Arial", 12, "bold"), justify="center",
            width=22, bg="#FFF8E1", fg="#3E2723", relief=tk.SUNKEN, bd=2
        )
        id_entry.pack(pady=(0, 12))
        id_entry.focus_set()
        id_entry.bind("<Return>", lambda e: self._start_from_main_menu())

        tk.Button(
            panel, text="▶️  MULAI BERMAIN", width=22,
            font=("Arial", 11, "bold"), bg="#43A047", fg="white",
            activebackground="#2E7D32", pady=6, cursor="hand2",
            command=self._start_from_main_menu
        ).pack(pady=3)

        tk.Button(
            panel, text="🏆  TOP REKOR SKOR", width=22,
            font=("Arial", 11, "bold"), bg="#FB8C00", fg="white",
            activebackground="#EF6C00", pady=6, cursor="hand2",
            command=self._show_high_scores_dialog
        ).pack(pady=3)

        tk.Button(
            panel, text="📜  RIWAYAT BERMAIN", width=22,
            font=("Arial", 11, "bold"), bg="#00897B", fg="white",
            activebackground="#00695C", pady=6, cursor="hand2",
            command=self._show_play_history_dialog
        ).pack(pady=3)

        tk.Button(
            panel, text="🚪  KELUAR", width=22,
            font=("Arial", 11, "bold"), bg="#E53935", fg="white",
            activebackground="#C62828", pady=6, cursor="hand2",
            command=self._quit_game
        ).pack(pady=(3, 0))

        def _render_menu(event=None):
            w = event.width if event else self.base_width
            h = event.height if event else (self.base_height + 78)
            if w < 10 or h < 10:
                return

            menu_canvas.delete("all")
            cell_w = w / self.cols
            cell_h = h / 6

            for r in range(6):
                for c in range(self.cols):
                    x1, y1 = c * cell_w, r * cell_h
                    x2, y2 = x1 + cell_w, y1 + cell_h
                    color = "#689F38" if (r + c) % 2 == 0 else "#7CB342"
                    menu_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#558B2F")

            decor_y = h * 0.80
            draw_plant(menu_canvas, {"obj": SunFlower(), "x": w * 0.12, "y": decor_y})
            draw_plant(menu_canvas, {"obj": Shooter(), "x": w * 0.23, "y": decor_y})
            draw_plant(menu_canvas, {"obj": Torchwood(), "x": w * 0.34, "y": decor_y})
            draw_zombie(
                menu_canvas,
                {"obj": BasicZombie(), "x": w * 0.85, "y": decor_y, "level": 1, "scale": 1.0}
            )

            cx = w // 2
            menu_canvas.create_rectangle(
                cx - 260, 20, cx + 260, 112,
                fill="#3E2723", outline="#FFD54F", width=3
            )
            menu_canvas.create_text(
                cx, 50,
                text="PLANT VS ZOMBIE",
                fill="#76FF03", font=("Arial", 25, "bold")
            )
            menu_canvas.create_text(
                cx, 88,
                text="SURVIVAL",
                fill="#FFEB3B", font=("Arial", 19, "bold")
            )

            menu_canvas.create_window(cx, max(295, h * 0.60), window=panel)

        menu_canvas.bind("<Configure>", _render_menu)
        _render_menu()

    def _start_from_main_menu(self):
        entered_id = self.player_id_var.get().strip()
        if not entered_id:
            messagebox.showwarning("ID Pemain Kosong", "Silakan ketik nama id_player Anda terlebih dahulu!")
            return
        self.id_player = entered_id
        self._start_game_screen()

    def _show_high_scores_dialog(self):
        """Menampilkan papan Top 5 Rekor Skor Tertinggi."""
        top_win = tk.Toplevel(self.root)
        top_win.title("Top Rekor Skor Tertinggi")
        top_win.configure(bg="#3E2723")
        top_win.resizable(False, False)
        top_win.transient(self.root)
        top_win.grab_set()

        tk.Label(
            top_win, text="🏆 TOP 5 REKOR SKOR TERTINGGI",
            font=("Arial", 14, "bold"), fg="#FFD54F", bg="#3E2723",
            padx=24, pady=12
        ).pack()

        table_frame = tk.Frame(top_win, bg="#2E1B16", padx=14, pady=10, bd=2, relief=tk.GROOVE)
        table_frame.pack(padx=18, pady=(0, 12), fill=tk.X)

        headers = ["No", "id_player", "Skor", "Terbunuh", "Waktu"]
        widths = [4, 16, 10, 10, 8]
        for col_idx, (h_text, w) in enumerate(zip(headers, widths)):
            tk.Label(
                table_frame, text=h_text, width=w,
                font=("Arial", 9, "bold"), fg="#FFEB3B", bg="#4E342E", pady=4
            ).grid(row=0, column=col_idx, padx=2, pady=(0, 4))

        records = self.highscore_mgr.get_top_scores()
        if not records:
            tk.Label(
                table_frame, text="Belum ada rekor tersimpan. Jadilah yang pertama!",
                font=("Arial", 10, "italic"), fg="#BCAAA4", bg="#2E1B16", pady=14
            ).grid(row=1, column=0, columnspan=5)
        else:
            for idx, rec in enumerate(records, start=1):
                row_bg = "#3E2723" if idx % 2 == 1 else "#33201B"
                vals = [
                    f"#{idx}",
                    rec.get("id_player", "-"),
                    str(rec.get("score", 0)),
                    f"{rec.get('kills', 0)} Z",
                    rec.get("time", "00:00")
                ]
                for col_idx, (val, w) in enumerate(zip(vals, widths)):
                    fg_c = "#76FF03" if col_idx == 2 else "white"
                    tk.Label(
                        table_frame, text=val, width=w,
                        font=("Arial", 9, "bold" if col_idx in (0, 2) else "normal"),
                        fg=fg_c, bg=row_bg, pady=4
                    ).grid(row=idx, column=col_idx, padx=2, pady=1)

        tk.Button(
            top_win, text="Tutup", width=14,
            font=("Arial", 10, "bold"), bg="#FF7043", fg="white",
            cursor="hand2", command=top_win.destroy
        ).pack(pady=(0, 14))

    # ==========================================================
    # JENDELA RIWAYAT HASIL BERMAIN (ZOMBIE, TANAMAN & SEKOP)
    # ==========================================================
    def _build_current_session_snapshot(self, status_title="Sesi Berjalan"):
        return {
            "status": status_title,
            "id_player": self.id_player or "-",
            "time": self._get_formatted_elapsed_time(),
            "score": self.score,
            "zombies_killed": self.zombies_killed,
            "small_killed": self.small_killed,
            "medium_killed": self.medium_killed,
            "large_killed": self.large_killed,
            "plant_counts": dict(self.plant_counts),
            "shovel_count": self.shovel_count,
            "action_logs": list(self.action_logs),
        }

    def _show_play_history_dialog(self, snapshot=None):
        """Menampilkan detail Riwayat Hasil Bermain (Zombie Kecil->Besar, Tanaman, & Sekop)."""
        was_running = self.is_running and not self.is_paused
        if was_running:
            self.is_paused = True

        data = snapshot
        if data is None:
            if self.is_running or self.tick_count > 0:
                data = self._build_current_session_snapshot("Sesi Saat Ini")
            elif self.session_histories:
                data = self.session_histories[-1]
            else:
                data = self._build_current_session_snapshot("Belum Ada Sesi")

        hist_win = tk.Toplevel(self.root)
        hist_win.title("Riwayat Hasil Bermain")
        hist_win.configure(bg="#3E2723")
        hist_win.resizable(False, False)
        hist_win.transient(self.root)
        hist_win.grab_set()

        def _close_dialog():
            hist_win.destroy()
            if was_running and self.is_running:
                self.is_paused = False
                self._game_loop()

        hist_win.protocol("WM_DELETE_WINDOW", _close_dialog)

        tk.Label(
            hist_win, text="📜 RIWAYAT HASIL BERMAIN",
            font=("Arial", 14, "bold"), fg="#FFD54F", bg="#3E2723",
            padx=24, pady=10
        ).pack()

        # Info Pemain & Ringkasan Skor
        info_bar = tk.Frame(hist_win, bg="#2E1B16", padx=12, pady=8, bd=2, relief=tk.GROOVE)
        info_bar.pack(padx=16, pady=(0, 8), fill=tk.X)

        tk.Label(
            info_bar,
            text=f"👤 Pemain: {data['id_player']}   |   ⏱️ Waktu: {data['time']}   |   🏆 Skor: {data['score']}",
            font=("Arial", 10, "bold"), fg="#80DEEA", bg="#2E1B16"
        ).pack()

        # Panel 2 Kolom: Kiri (Zombie Terbunuh), Kanan (Riwayat Penanaman & Sekop)
        mid_frame = tk.Frame(hist_win, bg="#3E2723")
        mid_frame.pack(padx=16, pady=(0, 8), fill=tk.X)

        # 1. Rincian Zombie Terbunuh (Kecil -> Sedang -> Besar)
        z_box = tk.LabelFrame(
            mid_frame, text=" 💀 Zombie Terbunuh (Kecil → Besar) ",
            font=("Arial", 9, "bold"), fg="#FFD54F", bg="#2E1B16", padx=10, pady=8
        )
        z_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        zombie_rows = [
            ("Zombie Kecil (Lv.1)", f"{data['small_killed']} ekor", "#A5D6A7"),
            ("Zombie Sedang [M] (Lv.2)", f"{data['medium_killed']} ekor", "#81D4FA"),
            ("Zombie Besar [XL] (Lv.3+)", f"{data['large_killed']} ekor", "#CE93D8"),
            ("TOTAL TERBUNUH", f"{data['zombies_killed']} ekor", "#76FF03"),
        ]
        for idx, (label_txt, val_txt, color_fg) in enumerate(zombie_rows):
            row_f = tk.Frame(z_box, bg="#2E1B16")
            row_f.pack(fill=tk.X, pady=2)
            tk.Label(
                row_f, text=label_txt, font=("Arial", 9, "bold" if idx == 3 else "normal"),
                fg=color_fg, bg="#2E1B16", anchor="w"
            ).pack(side=tk.LEFT)
            tk.Label(
                row_f, text=val_txt, font=("Arial", 9, "bold"),
                fg=color_fg, bg="#2E1B16", anchor="e"
            ).pack(side=tk.RIGHT)

        # 2. Rekap Penanaman & Pencabutan Tanaman (Sekop)
        p_box = tk.LabelFrame(
            mid_frame, text=" 🌱 Rekap Penanaman & Sekop ",
            font=("Arial", 9, "bold"), fg="#FFD54F", bg="#2E1B16", padx=10, pady=8
        )
        p_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(6, 0))

        pc = data["plant_counts"]
        plant_rows = [
            ("🌻 SunFlower (Bunga)", f"{pc.get('SunFlower', 0)}x", "#FFF59D"),
            ("🌱 Peashooter", f"{pc.get('Peashooter', 0)}x", "#A5D6A7"),
            ("🥔 Wall-nut", f"{pc.get('Wall-nut', 0)}x", "#BCAAA4"),
            ("🔥 Torchwood (Api)", f"{pc.get('Torchwood', 0)}x", "#FFAB91"),
            ("🌶️ Jalapeno (Cabai)", f"{pc.get('Jalapeno', 0)}x", "#EF9A9A"),
            ("🪓 Pencabut Tanaman (Sekop)", f"{data['shovel_count']}x", "#FF5252"),
        ]
        for label_txt, val_txt, color_fg in plant_rows:
            row_f = tk.Frame(p_box, bg="#2E1B16")
            row_f.pack(fill=tk.X, pady=1)
            tk.Label(
                row_f, text=label_txt, font=("Arial", 9),
                fg=color_fg, bg="#2E1B16", anchor="w"
            ).pack(side=tk.LEFT)
            tk.Label(
                row_f, text=val_txt, font=("Arial", 9, "bold"),
                fg=color_fg, bg="#2E1B16", anchor="e"
            ).pack(side=tk.RIGHT)

        # 3. Log Kronologis Aktivitas Penanaman & Pencabutan Tanaman
        log_box = tk.LabelFrame(
            hist_win, text=" 📋 Log Kronologis Penanaman & Pencabutan Tanaman ",
            font=("Arial", 9, "bold"), fg="#FFD54F", bg="#2E1B16", padx=8, pady=6
        )
        log_box.pack(padx=16, pady=(0, 10), fill=tk.BOTH)

        log_scroll = tk.Scrollbar(log_box)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        log_list = tk.Listbox(
            log_box, height=7, width=64,
            bg="#1E120E", fg="#EFEBE9", font=("Consolas", 9),
            yscrollcommand=log_scroll.set, bd=0, highlightthickness=0
        )
        log_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scroll.config(command=log_list.yview)

        logs = data.get("action_logs", [])
        if not logs:
            log_list.insert(tk.END, "Belum ada aktivitas penanaman atau pencabutan tanaman.")
        else:
            for item in logs:
                log_list.insert(tk.END, item)
            log_list.see(tk.END)

        tk.Button(
            hist_win, text="Tutup Riwayat", width=16,
            font=("Arial", 10, "bold"), bg="#FF7043", fg="white",
            cursor="hand2", command=_close_dialog
        ).pack(pady=(0, 12))

    # ==========================================================
    # LAYAR ARENA PERMAINAN (MENDUKUNG MAXIMIZE / RESIZE)
    # ==========================================================
    def _start_game_screen(self):
        self._clear_screen()
        self.main_container = tk.Frame(self.root, bg="#3E2723")
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self._setup_ui()
        self._reset_game()

    def _setup_ui(self):
        top_frame = tk.Frame(self.main_container, bg="#3E2723", pady=6, padx=10)
        top_frame.pack(fill=tk.X)

        sun_box = tk.Frame(top_frame, bg="#FFD54F", padx=8, pady=6, relief=tk.RIDGE, bd=2)
        sun_box.pack(side=tk.LEFT, padx=(0, 8))
        self.sun_label = tk.Label(
            sun_box, text=f"☀️\n{self.sun_points}",
            font=("Arial", 11, "bold"), bg="#FFD54F", fg="#3E2723"
        )
        self.sun_label.pack()

        plant_configs = [
            ("SunFlower", "Sun", 50),
            ("Peashooter", "Pea", 100),
            ("Wall-nut", "Wall", 50),
            ("Torchwood", "Api", 175),
            ("Jalapeno", "Cabai", 125),
        ]

        for plant_key, short_name, cost in plant_configs:
            card = tk.Canvas(
                top_frame, width=60, height=66,
                bg="#5D4037", highlightthickness=2, highlightbackground="#8D6E63",
                cursor="hand2"
            )
            card.pack(side=tk.LEFT, padx=2)
            card.bind("<Button-1>", lambda e, name=plant_key: self._select_plant(name))
            self.seed_cards[plant_key] = {
                "canvas": card,
                "label": short_name,
                "cost": cost
            }

        # Kartu Sekop (Shovel) untuk mencabut tanaman yang salah posisi
        self.shovel_card = tk.Canvas(
            top_frame, width=60, height=66,
            bg="#4E342E", highlightthickness=2, highlightbackground="#8D6E63",
            cursor="hand2"
        )
        self.shovel_card.pack(side=tk.LEFT, padx=(8, 2))
        self.shovel_card.bind("<Button-1>", lambda e: self._toggle_shovel())

        self._refresh_seed_cards()
        self._refresh_shovel_card()

        self.menu_btn = tk.Button(
            top_frame, text="⏸️ MENU",
            font=("Arial", 10, "bold"),
            bg="#FF7043", fg="white", activebackground="#E64A19",
            padx=10, pady=8, relief=tk.RAISED, bd=2, cursor="hand2",
            command=self._toggle_pause
        )
        self.menu_btn.pack(side=tk.RIGHT, padx=(6, 0))

        self.history_btn = tk.Button(
            top_frame, text="📜 RIWAYAT",
            font=("Arial", 10, "bold"),
            bg="#00897B", fg="white", activebackground="#00695C",
            padx=8, pady=8, relief=tk.RAISED, bd=2, cursor="hand2",
            command=self._show_play_history_dialog
        )
        self.history_btn.pack(side=tk.RIGHT, padx=(6, 0))

        right_panel = tk.Frame(top_frame, bg="#3E2723")
        right_panel.pack(side=tk.RIGHT, padx=4)

        self.player_badge = tk.Label(
            right_panel, text=f"👤 {self.id_player}",
            fg="#FFD54F", bg="#3E2723", font=("Arial", 9, "bold"), anchor="e"
        )
        self.player_badge.pack(fill=tk.X)

        self.score_label = tk.Label(
            right_panel, text="🏆 Skor: 0 | 💀 0",
            fg="#81C784", bg="#3E2723", font=("Arial", 9, "bold"), anchor="e"
        )
        self.score_label.pack(fill=tk.X)

        self.timer_label = tk.Label(
            right_panel, text="⏱️ 00:00 (Lv.1)",
            fg="#FFEB3B", bg="#3E2723", font=("Arial", 8, "bold"), anchor="e"
        )
        self.timer_label.pack(fill=tk.X)

        self.status_label = tk.Label(
            right_panel, text=f"Pilih: {self.selected_plant}",
            fg="white", bg="#3E2723", font=("Arial", 8), anchor="e"
        )
        self.status_label.pack(fill=tk.X)

        self.canvas = tk.Canvas(
            self.main_container,
            width=self.base_width,
            height=self.base_height,
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._on_grid_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _on_canvas_resize(self, event):
        """Menyesuaikan skala tampilan arena secara otomatis saat layar diperbesar."""
        if event.width > 10 and event.height > 10:
            self.width = event.width
            self.height = event.height
            self.scale_x = self.width / self.base_width
            self.scale_y = self.height / self.base_height
            if not self.is_running or self.is_paused:
                self._render_canvas()

    # ==========================================================
    # PENGELOLAAN SKOR & ZOMBIE TERBUNUH (KECIL, SEDANG, BESAR)
    # ==========================================================
    def _register_zombie_kill(self, z_data):
        self.zombies_killed += 1
        points = z_data.get("score_value", 100)
        self.score += points

        level = z_data.get("level", 1)
        if level == 1:
            self.small_killed += 1
        elif level == 2:
            self.medium_killed += 1
        else:
            self.large_killed += 1

        self.score_label.config(text=f"🏆 Skor: {self.score} | 💀 {self.zombies_killed}")

    # ==========================================================
    # FITUR MENU JEDA (LANJUT, RIWAYAT, MULAI ULANG, BERHENTI, MENU)
    # ==========================================================
    def _toggle_pause(self):
        if not self.is_running:
            return
        if self.is_paused:
            self._resume_game()
        else:
            self._pause_game()

    def _pause_game(self):
        if not self.is_running or self.is_paused:
            return
        self.is_paused = True
        self.shovel_mode = False
        self._refresh_shovel_card()
        self.status_label.config(text="Permainan Dijeda")
        self.menu_btn.config(text="▶️ LANJUT", bg="#66BB6A")

        self.canvas.create_rectangle(
            0, 0, self.width, self.height,
            fill="#000000", stipple="gray50", tags="pause_bg"
        )

        self.pause_overlay = tk.Frame(
            self.canvas, bg="#3E2723", bd=4, relief=tk.RIDGE, padx=28, pady=16
        )
        self.canvas.create_window(
            self.width // 2, self.height // 2,
            window=self.pause_overlay, tags="pause_menu"
        )

        tk.Label(
            self.pause_overlay, text="⏸️ PERMAINAN DIJEDA",
            font=("Arial", 15, "bold"), fg="#FFD54F", bg="#3E2723"
        ).pack(pady=(0, 4))

        tk.Label(
            self.pause_overlay,
            text=f"Pemain: {self.id_player}  |  Skor: {self.score}",
            font=("Arial", 10, "bold"), fg="#A5D6A7", bg="#3E2723"
        ).pack(pady=(0, 10))

        tk.Button(
            self.pause_overlay, text="▶️  Lanjut", width=22,
            font=("Arial", 10, "bold"), bg="#43A047", fg="white",
            activebackground="#2E7D32", pady=5, cursor="hand2",
            command=self._resume_game
        ).pack(pady=3)

        tk.Button(
            self.pause_overlay, text="📜  Riwayat Bermain", width=22,
            font=("Arial", 10, "bold"), bg="#00897B", fg="white",
            activebackground="#00695C", pady=5, cursor="hand2",
            command=self._show_play_history_dialog
        ).pack(pady=3)

        tk.Button(
            self.pause_overlay, text="🔄  Mulai Ulang", width=22,
            font=("Arial", 10, "bold"), bg="#FB8C00", fg="white",
            activebackground="#EF6C00", pady=5, cursor="hand2",
            command=self._restart_from_pause
        ).pack(pady=3)

        tk.Button(
            self.pause_overlay, text="⏹️  Berhenti Bermain", width=22,
            font=("Arial", 10, "bold"), bg="#8E24AA", fg="white",
            activebackground="#6A1B9A", pady=5, cursor="hand2",
            command=self._stop_game_with_summary
        ).pack(pady=3)

        tk.Button(
            self.pause_overlay, text="🏠  Ke Main Menu", width=22,
            font=("Arial", 10, "bold"), bg="#E53935", fg="white",
            activebackground="#C62828", pady=5, cursor="hand2",
            command=self.show_main_menu
        ).pack(pady=(3, 0))

    def _clear_pause_overlay(self):
        if self.pause_overlay:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        if hasattr(self, "canvas") and self.canvas.winfo_exists():
            self.canvas.delete("pause_bg")
            self.canvas.delete("pause_menu")

    def _resume_game(self):
        if not self.is_paused:
            return
        self.is_paused = False
        self.status_label.config(text=f"Pilih: {self.selected_plant}")
        self.menu_btn.config(text="⏸️ MENU", bg="#FF7043")
        self._clear_pause_overlay()
        self._game_loop()

    def _restart_from_pause(self):
        self._clear_pause_overlay()
        self.is_paused = False
        self.menu_btn.config(text="⏸️ MENU", bg="#FF7043")
        self._reset_game()

    def _stop_game_with_summary(self):
        self._clear_pause_overlay()
        self.is_paused = False
        self.is_running = False
        self.shovel_mode = False
        self.sound.stop_bgm()
        self.menu_btn.config(text="⏸️ MENU", bg="#FF7043")
        self.status_label.config(text="Permainan Dihentikan")

        self._render_canvas()
        self._display_result_board(
            title="PERMAINAN BERHENTI",
            subtitle="Sesi permainan dihentikan oleh pemain",
            accent_color="#CE93D8"
        )

    def _quit_game(self):
        self.id_player = ""
        if hasattr(self, "player_id_var"):
            self.player_id_var.set("")
        self.sound.stop_bgm()
        self.root.destroy()

    # ==========================================================
    # LOGIKA KARTU TANAMAN, SEKOP & INTERAKSI KLIK
    # ==========================================================
    def _refresh_seed_cards(self):
        for plant_key, info in self.seed_cards.items():
            card = info["canvas"]
            cost = info["cost"]
            label = info["label"]

            card.delete("all")
            is_selected = (self.selected_plant == plant_key and not self.shovel_mode)
            can_afford = (self.sun_points >= cost)

            bg_color = "#795548" if can_afford else "#3E2723"
            border_color = "#FFEB3B" if is_selected else ("#A1887F" if can_afford else "#4E342E")
            card.config(bg=bg_color, highlightbackground=border_color)

            card.create_text(
                30, 9, text=label,
                fill="white" if can_afford else "#9E9E9E",
                font=("Arial", 7, "bold")
            )
            draw_seed_icon(card, plant_key, 30, 31)

            card.create_rectangle(4, 50, 56, 63, fill="#2E1B16", outline="")
            card.create_text(
                30, 56, text=f"☀️ {cost}",
                fill="#FFD54F" if can_afford else "#757575",
                font=("Arial", 8, "bold")
            )

    def _refresh_shovel_card(self):
        """Menggambar ikon Sekop dan status aktif/nonaktif pada kartu Sekop."""
        if not self.shovel_card:
            return
        card = self.shovel_card
        card.delete("all")

        bg_color = "#B71C1C" if self.shovel_mode else "#4E342E"
        border_color = "#FFEB3B" if self.shovel_mode else "#A1887F"
        card.config(bg=bg_color, highlightbackground=border_color)

        card.create_text(
            30, 9, text="SEKOP",
            fill="#FFEB3B" if self.shovel_mode else "white",
            font=("Arial", 7, "bold")
        )

        # Pegangan atas sekop
        card.create_line(36, 15, 43, 22, fill="#D7CCC8", width=3)
        # Gagang kayu diagonal
        card.create_line(39, 19, 25, 33, fill="#A1887F", width=4)
        # Mata sekop logam
        card.create_polygon(
            28, 30, 20, 38, 17, 45, 24, 42, 32, 34,
            fill="#CFD8DC", outline="#546E7A", width=1.5
        )

        card.create_rectangle(4, 50, 56, 63, fill="#2E1B16", outline="")
        card.create_text(
            30, 56,
            text="AKTIF" if self.shovel_mode else "CABUT",
            fill="#FF5252" if self.shovel_mode else "#BCAAA4",
            font=("Arial", 7, "bold")
        )

    def _toggle_shovel(self):
        if self.is_paused or not self.is_running:
            return
        self.shovel_mode = not self.shovel_mode
        self._refresh_seed_cards()
        self._refresh_shovel_card()
        if self.shovel_mode:
            self.status_label.config(text="Sekop: Klik tanaman")
        else:
            self.status_label.config(text=f"Pilih: {self.selected_plant}")

    def _update_sun_ui(self):
        self.sun_label.config(text=f"☀️\n{self.sun_points}")
        self._refresh_seed_cards()

    def _select_plant(self, plant_name):
        if self.is_paused or not self.is_running:
            return
        self.shovel_mode = False
        self.selected_plant = plant_name
        self.status_label.config(text=f"Pilih: {plant_name}")
        self._refresh_seed_cards()
        self._refresh_shovel_card()

    def _dig_plant_at(self, row, col):
        """Mencabut tanaman pada petak (row, col), mengembalikan 50% sun, dan mencatat riwayat."""
        for p in self.plants[:]:
            if p["row"] == row and p["col"] == col:
                plant_obj = p["obj"]
                refund = getattr(plant_obj, "cost", 0) // 2
                self.plants.remove(p)
                if refund > 0:
                    self.sun_points += refund
                    self._update_sun_ui()

                self.shovel_count += 1
                self._record_action_log(
                    "CABUT (Sekop)",
                    f"{plant_obj.name} di Baris {row + 1}, Kolom {col + 1} (+{refund} Sun)"
                )

                self.sound.play("hit")
                self.status_label.config(text=f"Cabut {plant_obj.name} (+{refund}☀️)")
                return True
        return False

    def _on_right_click(self, event):
        """Klik kanan pada arena untuk membatalkan mode sekop dengan cepat."""
        if not self.is_running or self.is_paused:
            return
        if self.shovel_mode:
            self.shovel_mode = False
            self._refresh_seed_cards()
            self._refresh_shovel_card()
            self.status_label.config(text=f"Pilih: {self.selected_plant}")

    def _on_grid_click(self, event):
        if not self.is_running or self.is_paused:
            return

        # Konversi koordinat klik layar yang diperbesar ke koordinat grid rumput (setelah area rumah)
        real_x = (event.x / self.scale_x) - self.house_width
        real_y = event.y / self.scale_y
        if real_x < 0:
            return

        col = int(real_x // self.base_cell_size)
        row = int(real_y // self.base_cell_size)

        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return

        # Jika mode Sekop sedang aktif, cabut tanaman pada petak yang diklik
        if self.shovel_mode:
            if self._dig_plant_at(row, col):
                self.shovel_mode = False
                self._refresh_seed_cards()
                self._refresh_shovel_card()
            else:
                self.status_label.config(text="Petak kosong!")
            return

        for p in self.plants:
            if p["row"] == row and p["col"] == col:
                self.status_label.config(text="Petak terisi!")
                return

        if self.selected_plant == "SunFlower":
            plant_obj = SunFlower()
        elif self.selected_plant == "Wall-nut":
            plant_obj = Wall()
        elif self.selected_plant == "Torchwood":
            plant_obj = Torchwood()
        elif self.selected_plant == "Jalapeno":
            plant_obj = Jalapeno()
        else:
            plant_obj = Shooter()

        if self.sun_points >= plant_obj.cost:
            self.sun_points -= plant_obj.cost
            self._update_sun_ui()

            # Catat ke riwayat penanaman
            plant_key = self.selected_plant
            if plant_key in self.plant_counts:
                self.plant_counts[plant_key] += 1
            self._record_action_log(
                "TANAM",
                f"{plant_obj.name} di Baris {row + 1}, Kolom {col + 1} (-{plant_obj.cost} Sun)"
            )

            if isinstance(plant_obj, Jalapeno):
                for z in self.zombies[:]:
                    if z["row"] == row:
                        z["obj"].hp -= plant_obj.damage
                        if z["obj"].hp <= 0:
                            self._register_zombie_kill(z)
                            self.zombies.remove(z)
                self.fire_effects.append({"row": row, "timer": 5})
                self.status_label.config(text="Cabai Meledak!")
                return

            self.plants.append({
                "obj": plant_obj,
                "type": plant_obj.name,
                "row": row,
                "col": col,
                "x": self.house_width + col * self.base_cell_size + (self.base_cell_size // 2),
                "y": row * self.base_cell_size + (self.base_cell_size // 2),
                "cooldown": 0
            })
            self.status_label.config(text=f"Tanam {plant_obj.name}")
        else:
            self.status_label.config(text="Sun kurang!")

    # ==========================================================
    # TINGKAT KESULITAN, ZOMBIE BERTINGKAT & PAPAN HASIL
    # ==========================================================
    def _get_difficulty_stats(self):
        total_seconds = self.tick_count // 10
        elapsed_minutes = total_seconds / 60.0

        time_level = int(elapsed_minutes // 2) + 1
        kill_level = (self.zombies_killed // 15) + 1
        wave_level = max(time_level, kill_level)

        spawn_interval = max(14, int(68 * (0.82 ** (wave_level - 1))))
        speed_mult = min(2.2, 1.0 + ((wave_level - 1) * 0.08))

        if wave_level == 1:
            hp_mult = 1.0
        elif wave_level == 2:
            hp_mult = 1.4
        else:
            hp_mult = 1.9 + ((wave_level - 3) * 0.5)

        mins = total_seconds // 60
        secs = total_seconds % 60
        time_str = f"{mins:02d}:{secs:02d} (Lv.{wave_level})"

        return wave_level, spawn_interval, speed_mult, hp_mult, time_str

    def _spawn_zombie(self):
        row = random.randint(0, self.rows - 1)
        zombie_obj = BasicZombie()

        wave_level, _, _, hp_mult, _ = self._get_difficulty_stats()
        zombie_obj.hp = int(zombie_obj.hp * hp_mult)

        if wave_level == 1:
            scale = 0.85
            score_value = 100
        elif wave_level == 2:
            scale = 1.10
            score_value = 200
        else:
            scale = min(1.50, 1.32 + ((wave_level - 3) * 0.05))
            score_value = 300 + ((wave_level - 3) * 50)

        self.zombies.append({
            "obj": zombie_obj,
            "row": row,
            "x": float(self.base_width - 20),
            "y": float(row * self.base_cell_size + (self.base_cell_size // 2)),
            "speed": getattr(zombie_obj, "speed", 2),
            "level": wave_level,
            "scale": scale,
            "is_strong": wave_level >= 2,
            "score_value": score_value,
            "entering_door": False
        })

    def _reset_game(self):
        self.sun_points = 100
        self.score = 0
        self.zombies_killed = 0
        self.small_killed = 0
        self.medium_killed = 0
        self.large_killed = 0

        for k in self.plant_counts:
            self.plant_counts[k] = 0
        self.shovel_count = 0
        self.action_logs.clear()

        self.selected_plant = "Peashooter"
        self.shovel_mode = False
        self.is_running = True
        self.is_paused = False
        self.tick_count = 0

        self.plants.clear()
        self.zombies.clear()
        self.projectiles.clear()
        self.fire_effects.clear()

        # Siapkan 5 Mesin Pemotong Rumput (1 di setiap baris di depan teras rumah)
        self.lawnmowers = [
            {
                "row": r,
                "x": float(self.house_width - 26),
                "y": r * self.base_cell_size + (self.base_cell_size // 2),
                "triggered": False,
                "active": True
            }
            for r in range(self.rows)
        ]

        self._update_sun_ui()
        self._refresh_shovel_card()
        self.player_badge.config(text=f"👤 {self.id_player}")
        self.score_label.config(text="🏆 Skor: 0 | 💀 0")
        self.status_label.config(text=f"Pilih: {self.selected_plant}")
        self.timer_label.config(text="⏱️ 00:00 (Lv.1)")
        self.menu_btn.config(text="⏸️ MENU", bg="#FF7043")

        self.sound.start_bgm()
        self._game_loop()

    def _display_result_board(self, title, subtitle, accent_color):
        """Menampilkan papan hasil bermain lengkap & membuka jendela Riwayat Hasil Bermain."""
        survival_time_str = self._get_formatted_elapsed_time()
        session_snapshot = self._build_current_session_snapshot(title)
        self.session_histories.append(session_snapshot)

        is_new_record = self.highscore_mgr.is_high_score(self.score)

        self.canvas.create_rectangle(
            0, 0, self.width, self.height,
            fill="#121212", stipple="gray50"
        )

        cx, cy = self.width // 2, self.height // 2
        self.canvas.create_rectangle(
            cx - 245, cy - 165, cx + 245, cy + 165,
            fill="#2E1B16", outline=accent_color, width=3
        )

        self.canvas.create_text(
            cx, cy - 135,
            text=title, fill=accent_color, font=("Arial", 21, "bold")
        )
        self.canvas.create_text(
            cx, cy - 108,
            text=subtitle, fill="#E0E0E0", font=("Arial", 9, "bold")
        )

        if is_new_record:
            self.canvas.create_text(
                cx, cy - 88,
                text="🌟 REKOR SKOR TERTINGGI BARU! 🌟",
                fill="#FFEB3B", font=("Arial", 10, "bold")
            )

        self.canvas.create_line(cx - 215, cy - 72, cx + 215, cy - 72, fill="#8D6E63", width=1.5)

        self.canvas.create_text(
            cx, cy - 52,
            text=f"👤 id_player : {self.id_player}   |   ⏱️ Waktu : {survival_time_str}",
            fill="#80DEEA", font=("Arial", 10, "bold")
        )
        self.canvas.create_text(
            cx, cy - 26,
            text=f"💀 Zombie Terbunuh : {self.zombies_killed} ekor",
            fill="#FFD54F", font=("Arial", 11, "bold")
        )
        self.canvas.create_text(
            cx, cy - 4,
            text=f"(Kecil: {self.small_killed}  |  Sedang [M]: {self.medium_killed}  |  Besar [XL]: {self.large_killed})",
            fill="#BCAAA4", font=("Arial", 9, "bold")
        )

        pc = self.plant_counts
        self.canvas.create_text(
            cx, cy + 24,
            text=f"🌱 Tanam -> Bunga: {pc['SunFlower']} | Pea: {pc['Peashooter']} | Wall: {pc['Wall-nut']} | Api: {pc['Torchwood']} | Cabai: {pc['Jalapeno']}",
            fill="#A5D6A7", font=("Arial", 8, "bold")
        )
        self.canvas.create_text(
            cx, cy + 44,
            text=f"🪓 Cabut Tanaman (Sekop) : {self.shovel_count} kali",
            fill="#FF8A80", font=("Arial", 9, "bold")
        )

        self.canvas.create_line(cx - 215, cy + 64, cx + 215, cy + 64, fill="#8D6E63", width=1.5)

        self.canvas.create_text(
            cx, cy + 92,
            text=f"🏆 TOTAL SKOR : {self.score}",
            fill="#76FF03", font=("Arial", 17, "bold")
        )

        # Tombol langsung di papan hasil untuk melihat log riwayat rinci
        detail_btn = tk.Button(
            self.canvas, text="📜 Lihat Log Riwayat Penanaman & Sekop",
            font=("Arial", 9, "bold"), bg="#00897B", fg="white",
            cursor="hand2", command=lambda: self._show_play_history_dialog(session_snapshot)
        )
        self.canvas.create_window(cx, cy + 132, window=detail_btn)

        if is_new_record:
            confirmed_id = simpledialog.askstring(
                "Rekor Skor Tertinggi!",
                f"Selamat! Skor Anda ({self.score} poin) masuk Top Rekor!\n"
                "Konfirmasi atau ubah nama id_player untuk papan peringkat:",
                initialvalue=self.id_player,
                parent=self.root
            )
            if confirmed_id and confirmed_id.strip():
                self.id_player = confirmed_id.strip()
                session_snapshot["id_player"] = self.id_player

            self.highscore_mgr.add_record(
                id_player=self.id_player,
                score=self.score,
                kills=self.zombies_killed,
                time_str=survival_time_str
            )

        # Tampilkan jendela riwayat hasil bermain terperinci sebelum menanyakan main lagi
        self._show_play_history_dialog(session_snapshot)

        ulang = messagebox.askyesno(
            f"Hasil Bermain - {title}",
            f"👤 id_player : {self.id_player}\n"
            f"⏱️ Waktu Bertahan : {survival_time_str}\n"
            f"💀 Zombie Terbunuh : {self.zombies_killed} ekor "
            f"(Kecil: {self.small_killed}, Sedang: {self.medium_killed}, Besar: {self.large_killed})\n"
            f"🌱 Tanaman Ditanam : {sum(pc.values())}x  |  🪓 Cabut Sekop : {self.shovel_count}x\n"
            f"🏆 Total Skor Akhir : {self.score} Poin\n\n"
            "Klik YES untuk Main Lagi (pemain yang sama),\n"
            "atau NO untuk keluar ke Main Menu (nama pemain akan direset)."
        )
        if ulang:
            self._reset_game()
        else:
            self.show_main_menu()

    def _show_game_over(self):
        self.is_running = False
        self.shovel_mode = False
        self.sound.stop_bgm()
        self.sound.play("game_over")

        self._display_result_board(
            title="GAME OVER",
            subtitle="Zombie berhasil masuk lewat pintu rumah!",
            accent_color="#FF5252"
        )

    # ==========================================================
    # GAMBAR RUMAH, PINTU TERBUKA & 5 MESIN PEMOTONG RUMPUT
    # ==========================================================
    def _draw_house_and_yard(self):
        """Menggambar area rumah di sisi kiri lengkap dengan jalan setapak menuju pintu terbuka."""
        hw = self.house_width
        h = self.base_height
        door_row_y = 2 * self.base_cell_size + (self.base_cell_size // 2)

        # Latar teras batu di depan rumah
        self.canvas.create_rectangle(0, 0, hw, h, fill="#8D6E63", outline="")

        # Jalan setapak penghubung di depan rumah (jalur belok zombie menuju pintu tengah)
        self.canvas.create_rectangle(
            62, 16, 108, h - 16,
            fill="#BCAAA4", outline="#6D4C41", width=1.5
        )
        for r in range(self.rows):
            y1 = r * self.base_cell_size
            y2 = y1 + self.base_cell_size
            self.canvas.create_rectangle(
                62, y1 + 12, hw - 4, y2 - 12,
                fill="#A1887F", outline="#6D4C41", width=1.5
            )

        # Dinding utama rumah di sisi paling kiri (x: 0 -> 58)
        self.canvas.create_rectangle(0, 0, 58, h, fill="#EFEBE9", outline="#4E342E", width=2)
        for y_line in range(16, h, 18):
            self.canvas.create_line(0, y_line, 56, y_line, fill="#D7CCC8", width=1)

        # Atap genteng merah di sisi atas-kiri rumah
        self.canvas.create_polygon(
            0, 0, 72, 0, 58, 34, 0, 34,
            fill="#B71C1C", outline="#7F0000", width=2
        )
        self.canvas.create_line(0, 17, 64, 17, fill="#8E0000", width=1.5)

        # Jendela rumah (baris 1 dan baris 3)
        for win_row in (1, 3):
            wy = win_row * self.base_cell_size + 22
            self.canvas.create_rectangle(10, wy, 42, wy + 34, fill="#81D4FA", outline="#3E2723", width=2.5)
            self.canvas.create_line(26, wy, 26, wy + 34, fill="#3E2723", width=2)
            self.canvas.create_line(10, wy + 17, 42, wy + 17, fill="#3E2723", width=2)

        # PINTU RUMAH TERBUKA (di tengah rumah - baris 2 / index 2)
        door_top = 2 * self.base_cell_size + 4
        door_bottom = 3 * self.base_cell_size - 4
        # Kusen pintu & ruang dalam rumah yang gelap (area tujuan masuk zombie)
        self.canvas.create_rectangle(
            8, door_top, 56, door_bottom,
            fill="#140D0B", outline="#3E2723", width=3
        )
        # Daun pintu kayu yang terbuka menyamping ke luar
        self.canvas.create_polygon(
            56, door_top,
            78, door_top - 8,
            78, door_bottom + 6,
            56, door_bottom,
            fill="#6D4C41", outline="#3E2723", width=2
        )
        # Gagang pintu emas
        self.canvas.create_oval(
            71, door_row_y - 2, 75, door_row_y + 2,
            fill="#FFD54F", outline=""
        )

        # Keset merah di depan pintu terbuka
        self.canvas.create_rectangle(58, door_top + 14, 78, door_bottom - 14, fill="#D84315", outline="#4E342E")

        # Pembatas pinggir teras rumah dengan halaman rumput
        self.canvas.create_line(hw, 0, hw, h, fill="#33691E", width=3)

    def _draw_lawnmower(self, lm):
        """Menggambar 1 unit Mesin Pemotong Rumput (Lawn Mower)."""
        if not lm["active"]:
            return
        x, y = lm["x"], lm["y"]

        # Bayangan bawah
        self.canvas.create_oval(x - 22, y + 10, x + 22, y + 20, fill="#3E2723", outline="")

        # Pegangan dorong (handle) di bagian belakang (kiri)
        self.canvas.create_line(x - 12, y - 4, x - 24, y - 22, fill="#CFD8DC", width=3)
        self.canvas.create_line(x - 27, y - 22, x - 20, y - 22, fill="#212121", width=3.5)

        # Bodi utama mesin pemotong rumput (merah menyala)
        self.canvas.create_rectangle(
            x - 16, y - 6, x + 18, y + 11,
            fill="#E53935", outline="#7F0000", width=1.5
        )
        # Blok mesin di atas bodi
        self.canvas.create_rectangle(
            x - 8, y - 15, x + 8, y - 6,
            fill="#455A64", outline="#263238", width=1.5
        )
        # Tutup knalpot / aksen kuning
        self.canvas.create_rectangle(x - 4, y - 18, x + 4, y - 15, fill="#FFD54F", outline="")

        # Roda depan & roda belakang
        self.canvas.create_oval(x - 17, y + 5, x - 5, y + 17, fill="#212121", outline="#9E9E9E", width=1.5)
        self.canvas.create_oval(x + 6, y + 5, x + 18, y + 17, fill="#212121", outline="#9E9E9E", width=1.5)

    # ==========================================================
    # UPDATE LOGIKA & RENDER ARENA RESPONSIF
    # ==========================================================
    def _update_logic(self):
        self.tick_count += 1
        _, spawn_interval, speed_mult, _, time_str = self._get_difficulty_stats()
        self.timer_label.config(text=f"⏱️ {time_str}")

        for eff in self.fire_effects[:]:
            eff["timer"] -= 1
            if eff["timer"] <= 0:
                self.fire_effects.remove(eff)

        if self.tick_count % 50 == 0:
            self.sun_points += 25
            self._update_sun_ui()

        if self.tick_count % spawn_interval == 0:
            self._spawn_zombie()

        for p in self.plants:
            plant_obj = p["obj"]
            p["cooldown"] += 1

            if isinstance(plant_obj, SunFlower) and p["cooldown"] >= 75:
                self.sun_points += plant_obj.special_ability()
                self._update_sun_ui()
                p["cooldown"] = 0

            elif isinstance(plant_obj, Shooter) and p["cooldown"] >= 20:
                if any(z["row"] == p["row"] and not z.get("entering_door") for z in self.zombies):
                    self.projectiles.append({
                        "x": p["x"] + 20,
                        "y": p["y"],
                        "row": p["row"],
                        "damage": plant_obj.damage,
                        "is_fire": False
                    })
                    self.sound.play("shoot")
                    p["cooldown"] = 0

        for proj in self.projectiles[:]:
            proj["x"] += 12
            if proj["x"] > self.base_width:
                self.projectiles.remove(proj)
                continue

            if not proj["is_fire"]:
                for p in self.plants:
                    if isinstance(p["obj"], Torchwood) and p["row"] == proj["row"]:
                        if abs(proj["x"] - p["x"]) < 15:
                            proj["is_fire"] = True
                            proj["damage"] *= 2
                            break

            for z in self.zombies[:]:
                zombie_obj = z["obj"]
                if z["row"] == proj["row"] and abs(z["x"] - proj["x"]) < 20:
                    zombie_obj.hp -= proj["damage"]
                    self.sound.play("hit")
                    if proj in self.projectiles:
                        self.projectiles.remove(proj)
                    if zombie_obj.hp <= 0:
                        self._register_zombie_kill(z)
                        self.zombies.remove(z)
                    break

        # Update pergerakan & tabrakan 5 Mesin Pemotong Rumput
        for lm in self.lawnmowers:
            if not lm["active"]:
                continue

            if lm["triggered"]:
                lm["x"] += 22
                for z in self.zombies[:]:
                    if z["row"] == lm["row"] and abs(z["x"] - lm["x"]) < 32:
                        self._register_zombie_kill(z)
                        self.zombies.remove(z)
                        self.sound.play("hit")
                if lm["x"] > self.base_width + 30:
                    lm["active"] = False
            else:
                for z in self.zombies:
                    if z["row"] == lm["row"] and z["x"] <= lm["x"] + 24:
                        lm["triggered"] = True
                        self.status_label.config(text=f"Mesin Baris {lm['row'] + 1} Melaju!")
                        self.sound.play("shoot")
                        break

        # Koordinat tengah pintu rumah terbuka (baris ke-3 / index 2)
        door_target_y = float(2 * self.base_cell_size + (self.base_cell_size // 2))

        for z in self.zombies:
            zombie_obj = z["obj"]
            eating = False

            if not z.get("entering_door"):
                for p in self.plants[:]:
                    plant_obj = p["obj"]
                    if p["row"] == z["row"] and abs(z["x"] - p["x"]) < 30:
                        eating = True
                        if self.tick_count % 4 == 0:
                            self.sound.play("bite")
                        dmg = getattr(zombie_obj, "damage", 5)
                        plant_obj.hp -= max(1, dmg // 5)
                        if plant_obj.hp <= 0:
                            self.plants.remove(p)
                        break

            if not eating:
                step = max(2.2, z["speed"] * speed_mult)

                if z["x"] <= 95:
                    z["entering_door"] = True
                    dy = door_target_y - z["y"]

                    if abs(dy) > 4:
                        if z["x"] > 84:
                            z["x"] = max(84.0, z["x"] - step)
                        move_y = min(abs(dy), max(3.5, step * 1.4))
                        z["y"] += move_y if dy > 0 else -move_y
                    else:
                        z["y"] = door_target_y
                        z["x"] -= max(3.0, step * 1.2)
                else:
                    z["x"] -= z["speed"] * speed_mult

            if z.get("entering_door") and abs(z["y"] - door_target_y) <= 5 and z["x"] <= 32:
                self._render_canvas()
                self._show_game_over()
                return

    def _render_canvas(self):
        self.canvas.delete("all")

        # 1. Gambar Rumah & Pintu Terbuka di sisi kiri
        self._draw_house_and_yard()

        # 2. Gambar Petak Halaman Rumput (5 x 9) di sebelah kanan rumah
        for r in range(self.rows):
            for c in range(self.cols):
                x1 = self.house_width + c * self.base_cell_size
                y1 = r * self.base_cell_size
                x2 = x1 + self.base_cell_size
                y2 = y1 + self.base_cell_size
                color = "#7CB342" if (r + c) % 2 == 0 else "#8BC34A"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#558B2F")

        # 3. Efek ledakan api Jalapeno
        for eff in self.fire_effects:
            y1 = eff["row"] * self.base_cell_size
            y2 = y1 + self.base_cell_size
            self.canvas.create_rectangle(
                self.house_width, y1, self.base_width, y2,
                fill="#FF5722", stipple="gray50", outline=""
            )

        # 4. Gambar Tanaman
        for p in self.plants:
            draw_plant(self.canvas, p)
            if self.shovel_mode:
                x1 = self.house_width + p["col"] * self.base_cell_size + 4
                y1 = p["row"] * self.base_cell_size + 4
                x2 = x1 + self.base_cell_size - 8
                y2 = y1 + self.base_cell_size - 8
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    outline="#FF1744", width=2, dash=(4, 2)
                )

        # 5. Gambar 5 Mesin Pemotong Rumput
        for lm in self.lawnmowers:
            self._draw_lawnmower(lm)

        # 6. Gambar Zombie
        for z in self.zombies:
            draw_zombie(self.canvas, z)

        # 7. Gambar Peluru
        for proj in self.projectiles:
            bullet_color = "#FF3D00" if proj["is_fire"] else "#76FF03"
            radius = 8 if proj["is_fire"] else 6
            self.canvas.create_oval(
                proj["x"] - radius, proj["y"] - radius,
                proj["x"] + radius, proj["y"] + radius,
                fill=bullet_color
            )

        # Skalakan seluruh tampilan arena mengikuti ukuran layar saat jendela diperbesar
        self.canvas.scale("all", 0, 0, self.scale_x, self.scale_y)

    def _game_loop(self):
        if not self.is_running or self.is_paused:
            return
        self._update_logic()
        if self.is_running and not self.is_paused:
            self._render_canvas()
            self.root.after(100, self._game_loop)