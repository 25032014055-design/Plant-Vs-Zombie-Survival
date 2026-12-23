import os
import sys
import importlib.util

# 1. Tentukan folder tempat main.py berada (d:\Game_Test\Pvz_Game)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Daftarkan BASE_DIR dan semua sub-foldernya ke jalur pencarian Python
sys.path.insert(0, BASE_DIR)
for root, dirs, files in os.walk(BASE_DIR):
    if root not in sys.path:
        sys.path.insert(0, root)

# 3. Cari otomatis file .py mana pun yang menyimpan 'class PvZApplication'
PvZApplication = None

for root, dirs, files in os.walk(BASE_DIR):
    for file in files:
        if file.endswith(".py") and file != "main.py":
            filepath = os.path.join(root, file)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    if "class PvZApplication" in f.read():
                        spec = importlib.util.spec_from_file_location("game_module", filepath)
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        PvZApplication = getattr(module, "PvZApplication")
                        break
            except Exception:
                continue
    if PvZApplication:
        break

import tkinter as tk
from gui.game_gui import PvZGUI

def main():
    root = tk.Tk()
    app = PvZGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()