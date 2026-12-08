"""Ekstrakcja zdarzeń dryblingów, obliczanie minut gry i analiza statystyczna."""

from __future__ import annotations

import json
import math
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pandas as pd

RED_CARD_NAMES = {"Red Card", "Second Yellow"}
PITCH_LENGTH = 120.0
PITCH_WIDTH = 80.0
MIN_ATTEMPTS_DEFAULT = 10


def _timestamp_to_minutes(timestamp: str) -> float:
    """Konwertuje znacznik czasu StatsBomb 'HH:MM:SS.mmm' na minuty."""
    hours, minutes, seconds = timestamp.split(":")
    return int(hours) * 60.0 + int(minutes) + float(seconds) / 60.0


def classify_third(x: float) -> str:
    """Klasyfikuje współrzędną x (0-120) do jednej z trzech tercji boiska."""
    if x < 40.0:
        return "Defensywna (0–40)"
    if x < 80.0:
        return "Środkowa (40–80)"
    return "Atakująca (80–120)"


def wilson_ci(successes: int, trials: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    """Oblicza proporcję oraz 95% przedział ufności Wilsona (p, low, high)."""
    if trials <= 0:
        return 0.0, 0.0, 0.0
    p = successes / trials
    z2 = z * z
    denom = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denom
    half_width = (z * math.sqrt((p * (1.0 - p) / trials) + (z2 / (4.0 * trials * trials)))) / denom
    return p, max(0.0, center - half_width), min(1.0, center + half_width)


def _compute_match_minutes(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Wylicza minuty rozegrane w pojedynczym meczu (okresy 1–4, z uwzględnieniem zmian i czerwonych kartek)."""
    period_durations: dict[int, float] = {}
    for e in events:
        period = e.get("period", 0)
        if period not in (1, 2, 3, 4):
            continue
        ts_min = _timestamp_to_minutes(e["timestamp"])
        if e["type"]["name"] == "Half End":
            period_durations[period] = max(period_durations.get(period, 0.0), ts_min)
        elif period not in period_durations:
            period_durations[period] = ts_min

    # Fallback gdyby zdarzenie było po Half End (lub brak Half End)
    for e in events:
        period = e.get("period", 0)
        if period in (1, 2, 3, 4):
            ts_min = _timestamp_to_minutes(e["timestamp"])
            if ts_min > period_durations.get(period, 0.0):
                period_durations[period] = ts_min

    sorted_periods = sorted(period_durations)
    period_offsets: dict[int, float] = {}
    cumulative = 0.0
    for p in sorted_periods:
        period_offsets[p] = cumulative
        cumulative += period_durations[p]
    total_match_minutes = cumulative

    active_start: dict[int, float] = {}
    player_minutes: dict[int, float] = defaultdict(float)
    player_names: dict[int, str] = {}
    player_teams: dict[int, str] = {}
    appeared_players: set[int] = set()

    for e in events:
        period = e.get("period", 0)
        event_type = e["type"]["name"]
        team_name = e.get("team", {}).get("name", "")

        if event_type == "Starting XI":
            for item in e.get("tactics", {}).get("lineup", []):
                p = item["player"]
                pid = int(p["id"])
                player_names[pid] = p["name"]
                player_teams[pid] = team_name
                active_start[pid] = 0.0
                appeared_players.add(pid)
            continue

        if period not in period_offsets:
            continue

        elapsed = period_offsets[period] + _timestamp_to_minutes(e["timestamp"])

        if event_type == "Substitution":
            out_player = e["player"]
            out_id = int(out_player["id"])
            player_names[out_id] = out_player["name"]
            player_teams[out_id] = team_name
            if out_id in active_start:
                player_minutes[out_id] += max(0.0, elapsed - active_start.pop(out_id))

            in_player = e["substitution"]["replacement"]
            in_id = int(in_player["id"])
            player_names[in_id] = in_player["name"]
            player_teams[in_id] = team_name
            active_start[in_id] = elapsed
            appeared_players.add(in_id)

        elif event_type in ("Foul Committed", "Bad Behaviour"):
            card_name = (
                e.get("foul_committed", {}).get("card", {}).get("name")
                or e.get("bad_behaviour", {}).get("card", {}).get("name")
            )
            if card_name in RED_CARD_NAMES and "player" in e:
                pid = int(e["player"]["id"])
                if pid in active_start:
                    player_minutes[pid] += max(0.0, elapsed - active_start.pop(pid))

    for pid, start_min in active_start.items():
        player_minutes[pid] += max(0.0, total_match_minutes - start_min)

    return [
        {
            "player_id": pid,
            "player_name": player_names[pid],
            "team_name": player_teams[pid],
            "minutes_played": player_minutes[pid],
        }
        for pid in appeared_players
    ]


def load_dribbles_and_minutes(
    matches: list[dict[str, Any]],
    data_dir: Path = Path("data"),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Wczytuje wszystkie mecze z cache i zwraca tabele: (dribbles_df, minutes_df)."""
    events_dir = data_dir / "events"
    dribble_rows: list[dict[str, Any]] = []
    minute_rows: list[dict[str, Any]] = []

    for match in matches:
        match_id = int(match["match_id"])
        event_path = events_dir / f"{match_id}.json"
        with event_path.open("r", encoding="utf-8") as f:
            events = json.load(f)

        match_minutes = _compute_match_minutes(events)
        for row in match_minutes:
            row["match_id"] = match_id
            minute_rows.append(row)

        for e in events:
            if e["type"]["name"] != "Dribble":
                continue
            outcome = e.get("dribble", {}).get("outcome", {}).get("name", "Unknown")
            loc = e.get("location", [None, None])
            x = float(loc[0]) if loc[0] is not None else float("nan")
            y = float(loc[1]) if loc[1] is not None else float("nan")
            dribble_rows.append(
                {
                    "match_id": match_id,
                    "player_id": int(e["player"]["id"]),
                    "player_name": e["player"]["name"],
                    "team_name": e["team"]["name"],
                    "position": e.get("position", {}).get("name", "Unknown"),
                    "period": int(e.get("period", 0)),
                    "minute": int(e.get("minute", 0)),
                    "second": int(e.get("second", 0)),
                    "x": x,
                    "y": y,
                    "outcome": outcome,
                    "is_complete": outcome == "Complete",
                    "third": classify_third(x) if not math.isnan(x) else "Nieznana",
                }
            )

    dribbles_df = pd.DataFrame(dribble_rows)
    minutes_df = (
        pd.DataFrame(minute_rows)
        .groupby(["player_id", "player_name", "team_name"], as_index=False)
        .agg(
            matches_played=("match_id", "nunique"),
            minutes_played=("minutes_played", "sum"),
        )
    )
    return dribbles_df, minutes_df


def build_player_summary(
    dribbles_df: pd.DataFrame,
    minutes_df: pd.DataFrame,
    min_attempts: int = MIN_ATTEMPTS_DEFAULT,
) -> pd.DataFrame:
    """Buduje ranking zawodników z próbami, udanymi dryblingami, skutecznością i wskaźnikami na 90 minut."""
    primary_pos = (
        dribbles_df.groupby("player_id")["position"]
        .agg(lambda s: Counter(s).most_common(1)[0][0])
        .rename("primary_position")
    )

    agg = (
        dribbles_df.groupby(["player_id", "player_name", "team_name"], as_index=False)
        .agg(
            attempts=("is_complete", "size"),
            completed=("is_complete", "sum"),
        )
        .merge(primary_pos, on="player_id", how="left")
        .merge(
            minutes_df[["player_id", "matches_played", "minutes_played"]],
            on="player_id",
            how="left",
        )
    )

    agg["completed"] = agg["completed"].astype(int)
    agg["failed"] = agg["attempts"] - agg["completed"]
    agg["success_rate"] = agg["completed"] / agg["attempts"]

    ci_vals = [wilson_ci(int(c), int(a)) for c, a in zip(agg["completed"], agg["attempts"])]
    agg["ci_low"] = [v[1] for v in ci_vals]
    agg["ci_high"] = [v[2] for v in ci_vals]

    agg["attempts_per_90"] = agg["attempts"] / (agg["minutes_played"] / 90.0)
    agg["completed_per_90"] = agg["completed"] / (agg["minutes_played"] / 90.0)

    filtered = agg[agg["attempts"] >= min_attempts].copy()
    filtered = filtered.sort_values(
        by=["completed", "success_rate", "attempts"], ascending=[False, False, False]
    ).reset_index(drop=True)
    return filtered


def _normalize_text(text: str) -> str:
    """Usuwa znaki diakrytyczne i sprowadza tekst do małych liter."""
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(stripped.lower().split())


def resolve_player_name(dribbles_df: pd.DataFrame, query: str) -> str:
    """Dopasowuje zapytanie (bez względu na wielkość liter i polskie znaki) do nazwy zawodnika."""
    unique_names = sorted(dribbles_df["player_name"].dropna().unique().tolist())
    norm_query = _normalize_text(query)

    exact = [name for name in unique_names if _normalize_text(name) == norm_query]
    if exact:
        return exact[0]

    partial = [name for name in unique_names if norm_query in _normalize_text(name)]
    if len(partial) == 1:
        return partial[0]
    if len(partial) > 1:
        # Jeśli dopasowano kilku (np. samo imię), preferuj lidera liczby dryblingów
        counts = dribbles_df[dribbles_df["player_name"].isin(partial)]["player_name"].value_counts()
        return str(counts.index[0])

    raise ValueError(f"Nie znaleziono zawodnika z dryblingami pasującego do: '{query}'")


def build_thirds_summary(
    dribbles_df: pd.DataFrame,
    player_summary_df: pd.DataFrame,
    top_n_players: int = 8,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Porównuje skuteczność w trzech tercjach boiska (ogółem oraz dla topowych dryblerów) z przedziałami Wilsona."""
    third_order = ["Defensywna (0–40)", "Środkowa (40–80)", "Atakująca (80–120)"]

    overall_rows = []
    for third in third_order:
        sub = dribbles_df[dribbles_df["third"] == third]
        trials = int(len(sub))
        successes = int(sub["is_complete"].sum())
        p, low, high = wilson_ci(successes, trials)
        overall_rows.append(
            {
                "third": third,
                "attempts": trials,
                "completed": successes,
                "success_rate": p,
                "ci_low": low,
                "ci_high": high,
                "share_of_all": trials / len(dribbles_df) if len(dribbles_df) else 0.0,
            }
        )
    overall_thirds_df = pd.DataFrame(overall_rows)

    top_ids = player_summary_df.head(top_n_players)["player_id"].tolist()
    top_sub = dribbles_df[dribbles_df["player_id"].isin(top_ids)]
    player_rows = []
    for pid in top_ids:
        p_df = top_sub[top_sub["player_id"] == pid]
        pname = p_df["player_name"].iloc[0]
        team = p_df["team_name"].iloc[0]
        for third in third_order:
            t_df = p_df[p_df["third"] == third]
            trials = int(len(t_df))
            successes = int(t_df["is_complete"].sum())
            p, low, high = wilson_ci(successes, trials)
            player_rows.append(
                {
                    "player_id": pid,
                    "player_name": pname,
                    "team_name": team,
                    "third": third,
                    "attempts": trials,
                    "completed": successes,
                    "success_rate": p,
                    "ci_low": low,
                    "ci_high": high,
                }
            )
    player_thirds_df = pd.DataFrame(player_rows)
    return overall_thirds_df, player_thirds_df
