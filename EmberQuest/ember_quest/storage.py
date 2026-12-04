"""Прогресс сохраняется рядом с main.py; каталог можно переопределить."""
import json
import os
import sys
from pathlib import Path

PROJECT_DIR = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parents[1]
SAVE_DIR = Path(os.environ.get('EMBER_QUEST_SAVE_DIR', str(PROJECT_DIR)))

class Progress:
    def __init__(self, count):
        self.path = SAVE_DIR / 'progress.json'
        self.count = count
        self.unlocked, self.stars, self.muted = 1, {}, False
        self.warning = ''
        self.player_name = ''
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            self.unlocked = max(1, min(count, int(data.get('unlocked', 1))))
            raw = data.get('stars', {})
            if isinstance(raw, dict):
                self.stars = {str(i): max(0, min(3, int(raw.get(str(i), 0)))) for i in range(count)}
            self.muted = bool(data.get('muted', False))
            self.player_name = str(data.get('player_name', ''))[:20]
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.path.with_suffix('.tmp')
            temporary.write_text(json.dumps({'unlocked': self.unlocked, 'stars': self.stars,
                                             'muted': self.muted, 'player_name': self.player_name}, indent=2), encoding='utf-8')
            temporary.replace(self.path)
        except OSError:
            self.warning = 'Не удалось сохранить прогресс: проверьте доступ к папке игры.'

    def complete(self, index, stars):
        self.stars[str(index)] = max(stars, self.stars.get(str(index), 0))
        self.unlocked = min(self.count, max(self.unlocked, index + 2))
        self.save()
