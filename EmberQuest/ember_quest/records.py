"""Локальная таблица результатов: сортировка, место и запись JSON."""
import json
from uuid import uuid4
from .storage import SAVE_DIR

class Records:
    def __init__(self):
        self.path = SAVE_DIR / 'records.json'
        self.entries = []
        self.warning = ''
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(data, list):
                for row in data:
                    try:
                        name = str(row['name']).strip()[:20]
                        score, level = int(row['score']), int(row['level'])
                        elapsed = float(row['elapsed'])
                        if name and 0 <= score and 1 <= level <= 6 and 0 <= elapsed < 100000:
                            self.entries.append(dict(id=str(row['id']), name=name, score=score,
                                level=level, elapsed=elapsed, outcome=str(row.get('outcome','win'))))
                    except (KeyError, ValueError, TypeError, OverflowError):
                        continue
        except (OSError, ValueError, TypeError):
            pass

    def add(self, name, score, level, elapsed, outcome):
        row = dict(id=uuid4().hex, name=name.strip()[:20], score=int(score),
                   level=level, elapsed=round(elapsed, 2), outcome=outcome)
        self.entries.append(row)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.path.with_suffix('.tmp')
            temporary.write_text(json.dumps(self.entries, ensure_ascii=False, indent=2), encoding='utf-8')
            temporary.replace(self.path)
        except OSError:
            self.warning = 'Не удалось сохранить рекорды: проверьте доступ к папке игры.'
        return row['id']

    def ranked(self):
        return sorted(self.entries, key=lambda r: (-r['score'], r['elapsed'], r['id']))

    def visible(self, current_id=None):
        ranked = list(enumerate(self.ranked(), 1))
        shown = ranked[:10]
        current = next((pair for pair in ranked if pair[1]['id'] == current_id), None)
        if current and current[0] > 10:
            shown[-1] = current
        return shown
