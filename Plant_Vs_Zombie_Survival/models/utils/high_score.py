import json
import os


class HighScoreManager:
    def __init__(self, max_entries=5):
        self.max_entries = max_entries
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.filepath = os.path.join(base_dir, "highscores.json")
        self.scores = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
            except Exception:
                pass
        return []

    def _save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[HIGHSCORE ERROR] Gagal menyimpan rekor: {e}")

    def is_high_score(self, score: int) -> bool:
        if score <= 0:
            return False
        if len(self.scores) < self.max_entries:
            return True
        return score > self.scores[-1]["score"]

    def add_record(self, id_player: str, score: int, kills: int, time_str: str):
        clean_id = id_player.strip() or "Player"
        self.scores.append({
            "id_player": clean_id,
            "score": int(score),
            "kills": int(kills),
            "time": time_str
        })
        self.scores.sort(key=lambda x: x["score"], reverse=True)
        self.scores = self.scores[:self.max_entries]
        self._save()

    def get_top_scores(self):
        return self.scores