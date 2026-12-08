"""Pobieranie i lokalne buforowanie danych StatsBomb Open Data dla MŚ 2022."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests

BASE_URL = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMPETITION_ID = 43
SEASON_ID = 106
DEFAULT_DATA_DIR = Path("data")


def download_json(url: str, timeout: int = 30) -> Any:
    """Pobiera plik JSON spod wskazanego adresu URL."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def fetch_matches(data_dir: Path = DEFAULT_DATA_DIR, force: bool = False) -> list[dict[str, Any]]:
    """Pobiera listę meczów MŚ 2022 i zapisuje lokalnie w data/matches_43_106.json."""
    data_dir.mkdir(parents=True, exist_ok=True)
    matches_path = data_dir / f"matches_{COMPETITION_ID}_{SEASON_ID}.json"

    if matches_path.exists() and not force:
        with matches_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    url = f"{BASE_URL}/matches/{COMPETITION_ID}/{SEASON_ID}.json"
    matches = download_json(url)
    with matches_path.open("w", encoding="utf-8") as f:
        json.dump(matches, f, ensure_ascii=False)
    return matches


def _fetch_single_event_file(
    match_id: int,
    events_dir: Path,
    force: bool = False,
) -> tuple[int, bool]:
    """Pobiera zdarzenia dla pojedynczego meczu, jeśli brak pliku w cache."""
    event_path = events_dir / f"{match_id}.json"
    if event_path.exists() and not force:
        return match_id, False

    url = f"{BASE_URL}/events/{match_id}.json"
    events = download_json(url)
    with event_path.open("w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False)
    return match_id, True


def fetch_all_events(
    matches: list[dict[str, Any]],
    data_dir: Path = DEFAULT_DATA_DIR,
    force: bool = False,
    max_workers: int = 8,
) -> dict[str, int]:
    """Pobiera pliki zdarzeń dla wszystkich meczów turnieju i zwraca statystyki cache."""
    events_dir = data_dir / "events"
    events_dir.mkdir(parents=True, exist_ok=True)

    match_ids = [int(m["match_id"]) for m in matches]
    downloaded = 0
    cached = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_fetch_single_event_file, mid, events_dir, force): mid
            for mid in match_ids
        }
        for future in as_completed(futures):
            _, was_downloaded = future.result()
            if was_downloaded:
                downloaded += 1
            else:
                cached += 1

    return {"total": len(match_ids), "downloaded": downloaded, "cached": cached}


if __name__ == "__main__":
    matches = fetch_matches()
    stats = fetch_all_events(matches)
    print(
        f"Mecze: {stats['total']} | Pobrano nowych: {stats['downloaded']} | Z cache: {stats['cached']}"
    )
