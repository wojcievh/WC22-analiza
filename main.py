"""Główny skrypt uruchamiający całą analizę dryblingów MŚ 2022."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.fetch_data import fetch_all_events, fetch_matches
from src.process_data import (
    MIN_ATTEMPTS_DEFAULT,
    build_player_summary,
    build_thirds_summary,
    load_dribbles_and_minutes,
    resolve_player_name,
)
from src.visualize import (
    plot_player_pitch_map,
    plot_scatter_per90_vs_success,
    plot_thirds_wilson_ci,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analiza dryblingów na MŚ 2022 (StatsBomb Open Data).")
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="Folder cache dla danych JSON.")
    parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Folder na tabele CSV i wykresy PNG.")
    parser.add_argument("--min-attempts", type=int, default=MIN_ATTEMPTS_DEFAULT, help="Minimalna liczba prób dryblingu.")
    parser.add_argument(
        "--player",
        nargs="+",
        default=["Kylian", "Mbappé", "Lottin"],
        help="Zawodnik do wygenerowania mapy boiska (można wpisać bez cudzysłowu i bez wielkich liter).",
    )
    parser.add_argument("--force-download", action="store_true", help="Wymusza ponowne pobranie plików JSON.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("1. Wczytywanie / pobieranie danych MŚ 2022...")
    matches = fetch_matches(data_dir=args.data_dir, force=args.force_download)
    cache_stats = fetch_all_events(matches, data_dir=args.data_dir, force=args.force_download)
    print(
        f"   Mecze: {cache_stats['total']} | Pobrano: {cache_stats['downloaded']} | Z cache: {cache_stats['cached']}"
    )

    print("2. Ekstrakcja dryblingów i obliczanie minut gry...")
    dribbles_df, minutes_df = load_dribbles_and_minutes(matches, data_dir=args.data_dir)
    all_players_summary = build_player_summary(dribbles_df, minutes_df, min_attempts=1)
    player_summary = all_players_summary[all_players_summary["attempts"] >= args.min_attempts].reset_index(drop=True)
    overall_thirds, player_thirds = build_thirds_summary(dribbles_df, player_summary, top_n_players=6)

    player_query = " ".join(args.player)
    resolved_player = resolve_player_name(dribbles_df, player_query)

    # Zapis wyników tabelarycznych
    player_summary.to_csv(args.output_dir / "dribble_leaders.csv", index=False)
    overall_thirds.to_csv(args.output_dir / "thirds_overall.csv", index=False)
    player_thirds.to_csv(args.output_dir / "thirds_top_players.csv", index=False)

    print(f"\nTop 15 dryblerów (min. {args.min_attempts} prób):")
    display_cols = [
        "player_name",
        "team_name",
        "primary_position",
        "minutes_played",
        "attempts",
        "completed",
        "success_rate",
        "attempts_per_90",
        "completed_per_90",
    ]
    print(player_summary[display_cols].head(15).to_string(index=False))

    print("\nSkuteczność w tercjach boiska (95% CI Wilsona):")
    print(overall_thirds.to_string(index=False))

    print("\n3. Generowanie wykresów...")
    scatter_path = args.output_dir / "dribble_scatter.png"
    thirds_path = args.output_dir / "thirds_wilson_ci.png"

    if resolved_player == "Kylian Mbappé Lottin":
        pitch_path = args.output_dir / "pitch_map_mbappe.png"
    else:
        safe_name = resolved_player.lower().replace(" ", "_")
        pitch_path = args.output_dir / f"pitch_map_{safe_name}.png"

    plot_scatter_per90_vs_success(player_summary, scatter_path, min_attempts=args.min_attempts)
    plot_player_pitch_map(dribbles_df, all_players_summary, resolved_player, pitch_path)
    plot_thirds_wilson_ci(overall_thirds, player_thirds, thirds_path)

    print(f"   Zapisano: {scatter_path}")
    print(f"   Zapisano: {pitch_path}")
    print(f"   Zapisano: {thirds_path}")


if __name__ == "__main__":
    main()
