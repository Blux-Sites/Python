import json
import os
from typing import List, Optional, Any
from BaseModel import BrawlerDataset, BrawlerSearch


def _path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def _last_path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_edited.txt")


def _load() -> dict:
    with open(_path(), "r", encoding="utf-8") as f:
        return json.load(f)


def _save(raw: dict) -> None:
    with open(_path(), "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)


def load_dataset() -> BrawlerDataset:
    return BrawlerDataset(**_load())


def get_brawler_names() -> List[str]:
    return [b.name for b in load_dataset().brawlers]


def get_brawler_by_name(name: str) -> Optional[BrawlerSearch]:
    for b in load_dataset().brawlers:
        if b.name.lower() == name.lower():
            return b
    return None


def save_search(brawler_name: str, user_name: str) -> None:
    print(f"[save_search] {user_name} searched for {brawler_name}")


def set_last_edited(name: str) -> None:
    with open(_last_path(), "w", encoding="utf-8") as f:
        f.write(name)


def get_last_edited() -> Optional[BrawlerSearch]:
    p = _last_path()
    if not os.path.isfile(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        name = f.read().strip()
    return get_brawler_by_name(name) if name else None


def update_brawler_field(name: str, field: str, new_value: Any) -> Optional[BrawlerSearch]:
    raw = _load()
    for entry in raw.get("brawlers", []):
        if entry.get("name", "").lower() == name.lower():
            if field in {"hp", "attack_damage", "super_damage"} and isinstance(new_value, str):
                if new_value.strip().isdigit():
                    new_value = int(new_value.strip())
            entry[field] = new_value
            _save(raw)
            set_last_edited(entry["name"])
            return BrawlerSearch(**entry)
    return None
