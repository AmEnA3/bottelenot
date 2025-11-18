import json
import threading
import os
from typing import Dict, List, Optional


class JSONStorage:
    """Thread-safe JSON storage for user subscriptions and last-seen announcement titles.

    Structure saved to file:
    {
      "users": {"<user_id>": "faculty_key", ...},
      "last_seen": {"faculty_key": ["title1","title2"], ...}
    }
    """

    def __init__(self, path: str = "data.json"):
        self.path = path
        self.lock = threading.RLock()
        self.data = {"users": {}, "last_seen": {}}
        self._load()

    def _load(self):
        with self.lock:
            if os.path.exists(self.path):
                try:
                    with open(self.path, "r", encoding="utf-8") as f:
                        self.data = json.load(f)
                except Exception:
                    # If file is corrupted, start fresh but keep backup
                    try:
                        os.rename(self.path, self.path + ".bak")
                    except Exception:
                        pass
                    self.data = {"users": {}, "last_seen": {}}
            else:
                self._save()

    def _save(self):
        with self.lock:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)

    # User-related
    def set_user_faculty(self, user_id: int, faculty_key: str):
        with self.lock:
            self.data.setdefault("users", {})[str(user_id)] = faculty_key
            self._save()

    def get_user_faculty(self, user_id: int) -> Optional[str]:
        with self.lock:
            return self.data.get("users", {}).get(str(user_id))

    def get_users_by_faculty(self, faculty_key: str) -> List[int]:
        with self.lock:
            return [int(uid) for uid, fk in self.data.get("users", {}).items() if fk == faculty_key]

    # Last-seen titles
    def get_last_seen(self, faculty_key: str) -> List[str]:
        with self.lock:
            return list(self.data.get("last_seen", {}).get(faculty_key, []))

    def update_last_seen(self, faculty_key: str, titles: List[str]):
        with self.lock:
            self.data.setdefault("last_seen", {})[faculty_key] = titles
            self._save()

    # Utility
    def all_faculties(self) -> List[str]:
        with self.lock:
            return list(self.data.get("last_seen", {}).keys())
