import math
from models.plant import Shooter, SunFlower, Wall, Torchwood


def draw_plant(canvas, p):
    """Menggambar desain visual masing-masing tanaman di atas canvas Tkinter."""
    x, y = p["x"], p["y"]
    plant_obj = p["obj"]

    if isinstance(plant_obj, SunFlower):
        canvas.create_rectangle(x - 3, y + 10, x + 3, y + 30, fill="#2E7D32", outline="")
        canvas.create_oval(x - 16, y + 22, x, y + 31, fill="#43A047", outline="")
        canvas.create_oval(x, y + 22, x + 16, y + 31, fill="#43A047", outline="")

        for i in range(8):
            angle = math.radians(i * 45)
            px = x + math.cos(angle) * 16
            py = (y - 3) + math.sin(angle) * 16
            canvas.create_oval(
                px - 8, py - 8, px + 8, py + 8,
                fill="#FFD600", outline="#F57F17", width=1
            )

        canvas.create_oval(x - 14, y - 17, x + 14, y + 11, fill="#6D4C41", outline="#3E2723", width=1.5)
        canvas.create_oval(x - 7, y - 8, x - 3, y - 3, fill="black")
        canvas.create_oval(x + 3, y - 8, x + 7, y - 3, fill="black")
        canvas.create_arc(x - 7, y - 3, x + 7, y + 6, start=190, extent=160, style="arc", outline="#FFD54F", width=2)

    elif isinstance(plant_obj, Wall):
        canvas.create_polygon(x, y - 28, x - 8, y - 35, x + 4, y - 32, fill="#43A047")
        canvas.create_oval(x - 22, y - 28, x + 22, y + 28, fill="#A1887F", outline="#4E342E", width=2)
        canvas.create_oval(x - 17, y - 22, x + 17, y + 22, fill="#BCAAA4", outline="")
        canvas.create_oval(x - 11, y - 10, x - 3, y - 1, fill="white", outline="black")
        canvas.create_oval(x + 3, y - 10, x + 11, y - 1, fill="white", outline="black")
        canvas.create_oval(x - 8, y - 7, x - 5, y - 4, fill="black")
        canvas.create_oval(x + 6, y - 7, x + 9, y - 4, fill="black")
        canvas.create_line(x - 8, y + 10, x + 8, y + 10, fill="#3E2723", width=2)

    elif isinstance(plant_obj, Torchwood):
        canvas.create_rectangle(x - 18, y - 10, x + 18, y + 28, fill="#5D4037", outline="#3E2723", width=2)
        canvas.create_line(x - 8, y - 8, x - 8, y + 26, fill="#3E2723", width=1.5)
        canvas.create_line(x + 6, y - 8, x + 6, y + 26, fill="#3E2723", width=1.5)
        canvas.create_oval(x - 11, y + 2, x - 4, y + 9, fill="#FFEB3B", outline="#E65100")
        canvas.create_oval(x + 4, y + 2, x + 11, y + 9, fill="#FFEB3B", outline="#E65100")

        canvas.create_polygon(
            x - 20, y - 8, x - 12, y - 28, x - 4, y - 18,
            x, y - 34, x + 6, y - 18, x + 14, y - 27, x + 20, y - 8,
            fill="#FF3D00", outline=""
        )
        canvas.create_polygon(
            x - 13, y - 8, x - 6, y - 22, x, y - 14,
            x + 6, y - 24, x + 13, y - 8,
            fill="#FF9100", outline=""
        )
        canvas.create_polygon(
            x - 7, y - 8, x, y - 18, x + 7, y - 8,
            fill="#FFEA00", outline=""
        )

    else:
        canvas.create_rectangle(x - 4, y + 5, x + 2, y + 28, fill="#2E7D32", outline="")
        canvas.create_oval(x - 16, y + 21, x + 14, y + 30, fill="#43A047", outline="#1B5E20")
        canvas.create_polygon(x - 14, y - 10, x - 26, y - 18, x - 18, y - 2, fill="#388E3C")
        canvas.create_rectangle(x + 4, y - 13, x + 26, y - 1, fill="#4CAF50", outline="#1B5E20", width=1.5)
        canvas.create_oval(x + 21, y - 15, x + 29, y + 1, fill="#1B5E20", outline="#4CAF50", width=1.5)
        canvas.create_oval(x - 16, y - 20, x + 12, y + 6, fill="#66BB6A", outline="#1B5E20", width=1.5)
        canvas.create_oval(x - 2, y - 14, x + 5, y - 6, fill="black")
        canvas.create_oval(x, y - 13, x + 3, y - 10, fill="white")

    canvas.create_text(
        x, y + 34,
        text=f"HP:{plant_obj.hp}",
        fill="white", font=("Arial", 7, "bold")
    )


def draw_zombie(canvas, z):
    """Menggambar desain karakter Zombie dengan skala ukuran (Kecil -> Sedang -> Besar)."""
    x, y = z["x"], z["y"]
    zombie_obj = z["obj"]
    level = z.get("level", 1)
    scale = z.get("scale", 0.85)

    if level == 1:
        coat_color = "#4E342E"
        skin_color = "#9CCC65"
        tier_tag = ""
    elif level == 2:
        coat_color = "#1565C0"
        skin_color = "#8BC34A"
        tier_tag = " [M]"
    else:
        coat_color = "#4A148C"
        skin_color = "#7CB342"
        tier_tag = " [XL]"

    pants_color = "#263238"

    canvas.create_rectangle(
        x - 8 * scale, y + 12 * scale, x - 2 * scale, y + 30 * scale,
        fill=pants_color, outline=""
    )
    canvas.create_rectangle(
        x + 2 * scale, y + 12 * scale, x + 8 * scale, y + 30 * scale,
        fill=pants_color, outline=""
    )

    canvas.create_rectangle(
        x - 12 * scale, y - 8 * scale, x + 12 * scale, y + 14 * scale,
        fill=coat_color, outline="#1B1B1B", width=max(1, int(1.5 * scale))
    )
    canvas.create_polygon(
        x - 4 * scale, y - 8 * scale,
        x, y + 6 * scale,
        x + 4 * scale, y - 8 * scale,
        fill="#D32F2F"
    )

    canvas.create_rectangle(
        x - 24 * scale, y - 4 * scale, x - 8 * scale, y + 2 * scale,
        fill=coat_color, outline=""
    )
    canvas.create_oval(
        x - 28 * scale, y - 5 * scale, x - 22 * scale, y + 3 * scale,
        fill=skin_color, outline="#33691E"
    )

    canvas.create_oval(
        x - 13 * scale, y - 30 * scale, x + 13 * scale, y - 6 * scale,
        fill=skin_color, outline="#33691E", width=max(1, int(1.5 * scale))
    )
    canvas.create_line(
        x - 4 * scale, y - 30 * scale, x - 7 * scale, y - 35 * scale,
        fill="#212121", width=max(1, int(2 * scale))
    )
    canvas.create_line(
        x + 2 * scale, y - 30 * scale, x + 4 * scale, y - 35 * scale,
        fill="#212121", width=max(1, int(2 * scale))
    )

    eye_pupil = "#D50000" if level >= 3 else "black"
    canvas.create_oval(
        x - 9 * scale, y - 23 * scale, x - 2 * scale, y - 16 * scale,
        fill="white", outline="black"
    )
    canvas.create_oval(
        x + 1 * scale, y - 22 * scale, x + 7 * scale, y - 17 * scale,
        fill="white", outline="black"
    )
    canvas.create_oval(
        x - 7 * scale, y - 21 * scale, x - 5 * scale, y - 19 * scale,
        fill=eye_pupil
    )
    canvas.create_oval(
        x + 3 * scale, y - 20 * scale, x + 5 * scale, y - 18 * scale,
        fill=eye_pupil
    )
    canvas.create_line(
        x - 7 * scale, y - 11 * scale, x + 6 * scale, y - 12 * scale,
        fill="#3E2723", width=max(1, int(2 * scale))
    )

    canvas.create_text(
        x, y - (38 * scale),
        text=f"{zombie_obj.hp}{tier_tag}",
        fill="#FFEB3B" if level >= 2 else "white",
        font=("Arial", 8 if level == 1 else 9, "bold")
    )


def draw_seed_icon(canvas, plant_type, cx, cy):
    """Menggambar ikon miniatur tanaman untuk kartu tombol pilihan di bagian atas."""
    if plant_type == "SunFlower":
        canvas.create_rectangle(cx - 2, cy + 5, cx + 2, cy + 16, fill="#2E7D32", outline="")
        for i in range(8):
            angle = math.radians(i * 45)
            px = cx + math.cos(angle) * 9
            py = (cy - 2) + math.sin(angle) * 9
            canvas.create_oval(px - 4.5, py - 4.5, px + 4.5, py + 4.5, fill="#FFD600", outline="#F57F17")
        canvas.create_oval(cx - 7, cy - 9, cx + 7, cy + 5, fill="#6D4C41", outline="#3E2723")
        canvas.create_oval(cx - 4, cy - 4, cx - 2, cy - 2, fill="black")
        canvas.create_oval(cx + 2, cy - 4, cx + 4, cy - 2, fill="black")

    elif plant_type == "Wall-nut":
        canvas.create_oval(cx - 11, cy - 14, cx + 11, cy + 14, fill="#A1887F", outline="#4E342E", width=1.5)
        canvas.create_oval(cx - 6, cy - 5, cx - 2, cy, fill="white", outline="black")
        canvas.create_oval(cx + 2, cy - 5, cx + 6, cy, fill="white", outline="black")
        canvas.create_oval(cx - 4, cy - 4, cx - 3, cy - 2, fill="black")
        canvas.create_oval(cx + 3, cy - 4, cx + 4, cy - 2, fill="black")

    elif plant_type == "Torchwood":
        canvas.create_rectangle(cx - 10, cy - 4, cx + 10, cy + 15, fill="#5D4037", outline="#3E2723")
        canvas.create_polygon(
            cx - 11, cy - 3, cx - 6, cy - 16, cx, cy - 10,
            cx + 6, cy - 16, cx + 11, cy - 3,
            fill="#FF3D00", outline=""
        )
        canvas.create_polygon(
            cx - 6, cy - 3, cx, cy - 12, cx + 6, cy - 3,
            fill="#FFEA00", outline=""
        )

    elif plant_type == "Jalapeno":
        canvas.create_line(cx, cy - 12, cx + 4, cy - 17, fill="#2E7D32", width=2.5)
        canvas.create_oval(cx - 7, cy - 12, cx + 7, cy + 15, fill="#D50000", outline="#7F0000", width=1.5)
        canvas.create_oval(cx - 4, cy - 5, cx - 1, cy - 1, fill="white", outline="black")
        canvas.create_oval(cx + 1, cy - 5, cx + 4, cy - 1, fill="white", outline="black")

    else:
        canvas.create_rectangle(cx - 2, cy + 3, cx + 1, cy + 15, fill="#2E7D32", outline="")
        canvas.create_rectangle(cx + 2, cy - 7, cx + 14, cy, fill="#4CAF50", outline="#1B5E20")
        canvas.create_oval(cx + 11, cy - 8, cx + 16, cy + 1, fill="#1B5E20", outline="#4CAF50")
        canvas.create_oval(cx - 9, cy - 11, cx + 6, cy + 3, fill="#66BB6A", outline="#1B5E20")
        canvas.create_oval(cx - 1, cy - 8, cx + 3, cy - 4, fill="black")

