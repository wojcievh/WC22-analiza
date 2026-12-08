"""Wizualizacje analizy dryblingów z MŚ 2022."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Rectangle
import numpy as np
import pandas as pd

SHORT_NAME_MAP = {
    "Kylian Mbappé Lottin": "Kylian Mbappé",
    "Lionel Andrés Messi Cuccittini": "Lionel Messi",
    "Ángel Fabián Di María Hernández": "Ángel Di María",
    "Neymar da Silva Santos Junior": "Neymar",
    "Nicholas Williams Arthuer": "Nico Williams",
    "Antony Matheus dos Santos": "Antony",
    "Daniel Olmo Carvajal": "Dani Olmo",
    "Vinícius José Paixão de Oliveira Júnior": "Vinícius Jr.",
    "Aziz Eraltay Behich": "Aziz Behich",
}


def short_name(full_name: str) -> str:
    """Skraca pełne nazwiska z bazy StatsBomb do czytelnych etykiet wykresu."""
    if full_name in SHORT_NAME_MAP:
        return SHORT_NAME_MAP[full_name]
    return full_name


def draw_statsbomb_pitch(ax: plt.Axes, line_color: str = "#cbd5e1", bg_color: str = "#0f172a") -> None:
    """Rysuje boisko piłkarskie w układzie współrzędnych StatsBomb (120 x 80)."""
    ax.set_facecolor(bg_color)

    # Obrys boiska i linia środkowa
    ax.plot([0, 120, 120, 0, 0], [0, 0, 80, 80, 0], color=line_color, lw=1.6, zorder=1)
    ax.plot([60, 60], [0, 80], color=line_color, lw=1.4, zorder=1)
    ax.add_patch(Circle((60, 40), 10, fill=False, edgecolor=line_color, lw=1.4, zorder=1))
    ax.add_patch(Circle((60, 40), 0.6, color=line_color, zorder=1))

    # Pola karne (18x44) i pola bramkowe (6x20)
    ax.add_patch(Rectangle((0, 18), 18, 44, fill=False, edgecolor=line_color, lw=1.4, zorder=1))
    ax.add_patch(Rectangle((102, 18), 18, 44, fill=False, edgecolor=line_color, lw=1.4, zorder=1))
    ax.add_patch(Rectangle((0, 30), 6, 20, fill=False, edgecolor=line_color, lw=1.2, zorder=1))
    ax.add_patch(Rectangle((114, 30), 6, 20, fill=False, edgecolor=line_color, lw=1.2, zorder=1))

    # Punkty karne i łuki
    ax.add_patch(Circle((12, 40), 0.5, color=line_color, zorder=1))
    ax.add_patch(Circle((108, 40), 0.5, color=line_color, zorder=1))
    ax.add_patch(Arc((12, 40), 20, 20, angle=0, theta1=308, theta2=52, color=line_color, lw=1.3, zorder=1))
    ax.add_patch(Arc((108, 40), 20, 20, angle=0, theta1=128, theta2=232, color=line_color, lw=1.3, zorder=1))

    # Bramki (wizualizacja poza linią końcową)
    ax.plot([0, -2, -2, 0], [36, 36, 44, 44], color=line_color, lw=1.4, zorder=1)
    ax.plot([120, 122, 122, 120], [36, 36, 44, 44], color=line_color, lw=1.4, zorder=1)

    ax.set_xlim(-4, 124)
    ax.set_ylim(86, -6)
    ax.set_aspect("equal")
    ax.axis("off")


def plot_scatter_per90_vs_success(
    player_summary_df: pd.DataFrame,
    output_path: Path,
    min_attempts: int = 10,
) -> None:
    """Tworzy wykres punktowy: próby dryblingu na 90 min vs skuteczność (%)."""
    df = player_summary_df.copy()
    df["success_pct"] = df["success_rate"] * 100.0

    fig, ax = plt.subplots(figsize=(12, 8), dpi=180)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#f8fafc")

    sizes = 45 + (df["completed"] ** 1.45) * 4.5
    scatter = ax.scatter(
        df["attempts_per_90"],
        df["success_pct"],
        s=sizes,
        c=df["completed_per_90"],
        cmap="viridis",
        alpha=0.88,
        edgecolors="#0f172a",
        linewidths=0.9,
        zorder=3,
    )

    cbar = fig.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label("Udane dryblingi na 90 min", fontsize=10, fontweight="bold")

    med_x = float(df["attempts_per_90"].median())
    mean_y = float(df["completed"].sum() / df["attempts"].sum() * 100.0)
    ax.axvline(med_x, color="#64748b", linestyle="--", lw=1.1, alpha=0.8, zorder=2)
    ax.axhline(mean_y, color="#64748b", linestyle="--", lw=1.1, alpha=0.8, zorder=2)

    ax.text(
        med_x + 0.12,
        16.5,
        f"Mediana prób/90: {med_x:.2f}",
        fontsize=8.5,
        color="#475569",
    )
    ax.text(
        1.1,
        mean_y + 1.0,
        f"Średnia skuteczność grupy: {mean_y:.1f}%",
        fontsize=8.5,
        color="#475569",
    )

    # Adnotacje z ręcznie dobranymi przesunięciami dla najciekawszych zawodników
    label_offsets = {
        "Jamal Musiala": (-110, -22),
        "Ángel Fabián Di María Hernández": (-28, 16),
        "Kylian Mbappé Lottin": (-96, -24),
        "Lionel Andrés Messi Cuccittini": (-108, 12),
        "Kingsley Coman": (10, -3),
        "Azzedine Ounahi": (10, 4),
        "Mohammed Kudus": (10, 8),
        "Mateo Kovačić": (10, -10),
        "Alphonso Davies": (10, -14),
        "Tajon Buchanan": (10, 6),
        "Nicholas Williams Arthuer": (10, 10),
        "Neymar da Silva Santos Junior": (-18, -18),
        "Antony Matheus dos Santos": (10, -5),
        "Hakim Ziyech": (10, -8),
        "Daniel Olmo Carvajal": (10, -4),
        "Sofiane Boufal": (-95, 12),
    }

    for _, row in df.iterrows():
        pname = row["player_name"]
        if pname not in label_offsets:
            continue
        dx, dy = label_offsets[pname]
        label = f"{short_name(pname)} ({int(row['completed'])}/{int(row['attempts'])})"
        ax.annotate(
            label,
            xy=(row["attempts_per_90"], row["success_pct"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="semibold",
            color="#0f172a",
            arrowprops={"arrowstyle": "-", "color": "#94a3b8", "lw": 0.7},
            zorder=4,
        )

    ax.set_title(
        "MŚ 2022: Próby dryblingów na 90 minut a skuteczność",
        fontsize=15,
        fontweight="bold",
        color="#0f172a",
        pad=18,
    )
    ax.text(
        0.5,
        1.01,
        f"Zawodnicy z min. {min_attempts} próbami (N = {len(df)}) | Wielkość punktu = liczba udanych dryblingów",
        transform=ax.transAxes,
        ha="center",
        fontsize=10,
        color="#475569",
    )
    ax.set_xlabel("Próby dryblingów na 90 minut", fontsize=11, fontweight="bold", color="#1e293b")
    ax.set_ylabel("Skuteczność dryblingów (%)", fontsize=11, fontweight="bold", color="#1e293b")
    ax.set_xlim(0.8, max(df["attempts_per_90"]) + 1.1)
    ax.set_ylim(14, 99)
    ax.grid(True, linestyle=":", alpha=0.5, color="#cbd5e1", zorder=0)

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def plot_player_pitch_map(
    dribbles_df: pd.DataFrame,
    player_summary_df: pd.DataFrame,
    player_name: str,
    output_path: Path,
) -> None:
    """Rysuje mapę boiska z udanymi i nieudanymi dryblingami wybranego zawodnika."""
    p_df = dribbles_df[dribbles_df["player_name"] == player_name].copy()
    if p_df.empty:
        raise ValueError(f"Brak danych dryblingów dla zawodnika: {player_name}")

    p_meta = player_summary_df[player_summary_df["player_name"] == player_name]
    team = p_df["team_name"].iloc[0]
    total = len(p_df)
    complete_df = p_df[p_df["is_complete"]]
    incomplete_df = p_df[~p_df["is_complete"]]
    rate = len(complete_df) / total * 100.0

    fig, ax = plt.subplots(figsize=(12, 8), dpi=180)
    fig.patch.set_facecolor("#0f172a")
    draw_statsbomb_pitch(ax, line_color="#cbd5e1", bg_color="#0f172a")

    # Granice tercji boiska
    for x_line in (40, 80):
        ax.plot([x_line, x_line], [0, 80], color="#475569", linestyle="--", lw=1.2, zorder=1)

    ax.scatter(
        incomplete_df["x"],
        incomplete_df["y"],
        s=115,
        marker="X",
        color="#f43f5e",
        edgecolors="#ffffff",
        linewidths=0.7,
        alpha=0.92,
        label=f"Nieudane ({len(incomplete_df)})",
        zorder=3,
    )
    ax.scatter(
        complete_df["x"],
        complete_df["y"],
        s=125,
        marker="o",
        color="#10b981",
        edgecolors="#ffffff",
        linewidths=0.9,
        alpha=0.95,
        label=f"Udane ({len(complete_df)})",
        zorder=4,
    )

    # Podsumowanie w każdej tercji
    thirds = [
        ("Defensywna", 20, "Defensywna (0–40)"),
        ("Środkowa", 60, "Środkowa (40–80)"),
        ("Atakująca", 100, "Atakująca (80–120)"),
    ]
    for label_short, x_center, third_key in thirds:
        sub = p_df[p_df["third"] == third_key]
        n_t = len(sub)
        c_t = int(sub["is_complete"].sum())
        pct_t = (c_t / n_t * 100.0) if n_t > 0 else 0.0
        ax.text(
            x_center,
            -2.0,
            f"{label_short}: {c_t}/{n_t} ({pct_t:.0f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#e2e8f0",
        )

    # Kierunek ataku (pod boiskiem, bo oś Y jest odwrócona jak w układzie StatsBomb)
    ax.annotate(
        "",
        xy=(78, 83.2),
        xytext=(42, 83.2),
        arrowprops={"arrowstyle": "->", "color": "#94a3b8", "lw": 1.6},
    )
    ax.text(60, 84.3, "Kierunek ataku (lewe skrzydło u góry)", ha="center", va="top", fontsize=9.5, color="#94a3b8")

    per90_info = ""
    if not p_meta.empty:
        r = p_meta.iloc[0]
        per90_info = f" | {r['attempts_per_90']:.2f} prób/90 | {r['minutes_played']:.0f} min"

    ax.set_title(
        f"{short_name(player_name)} ({team}) — mapa dryblingów na MŚ 2022\n"
        f"Łącznie: {len(complete_df)}/{total} udanych ({rate:.1f}%){per90_info}",
        fontsize=14,
        fontweight="bold",
        color="#f8fafc",
        pad=14,
    )

    legend = ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.03, 0.06),
        frameon=True,
        facecolor="#1e293b",
        edgecolor="#475569",
        labelcolor="#f8fafc",
        fontsize=10,
    )
    legend.set_zorder(5)

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def plot_thirds_wilson_ci(
    overall_thirds_df: pd.DataFrame,
    player_thirds_df: pd.DataFrame,
    output_path: Path,
) -> None:
    """Porównuje skuteczność w trzech tercjach boiska z 95% przedziałami ufności Wilsona."""
    fig, (ax_left, ax_right) = plt.subplots(
        1, 2, figsize=(15, 6.8), dpi=180, gridspec_kw={"width_ratios": [1.0, 1.45]}
    )
    fig.patch.set_facecolor("#ffffff")

    # Lewy panel: cały turniej
    ax_left.set_facecolor("#f8fafc")
    thirds = overall_thirds_df["third"].tolist()
    x_pos = np.arange(len(thirds))
    rates = overall_thirds_df["success_rate"].to_numpy() * 100.0
    err_low = rates - overall_thirds_df["ci_low"].to_numpy() * 100.0
    err_high = overall_thirds_df["ci_high"].to_numpy() * 100.0 - rates

    colors = ["#0ea5e9", "#6366f1", "#f97316"]
    bars = ax_left.bar(
        x_pos,
        rates,
        width=0.55,
        color=colors,
        alpha=0.88,
        edgecolor="#0f172a",
        linewidth=0.9,
        zorder=3,
    )
    ax_left.errorbar(
        x_pos,
        rates,
        yerr=[err_low, err_high],
        fmt="none",
        ecolor="#0f172a",
        elinewidth=1.8,
        capsize=6,
        zorder=4,
    )

    for i, row in overall_thirds_df.iterrows():
        top_y = row["ci_high"] * 100.0 + 2.2
        ax_left.text(
            i,
            top_y,
            f"{row['success_rate']*100:.1f}%\n[{row['ci_low']*100:.1f}–{row['ci_high']*100:.1f}%]\n"
            f"({int(row['completed'])}/{int(row['attempts'])})",
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="semibold",
            color="#0f172a",
        )

    ax_left.set_xticks(x_pos)
    ax_left.set_xticklabels(["Defensywna\n(0–40)", "Środkowa\n(40–80)", "Atakująca\n(80–120)"], fontsize=10)
    ax_left.set_ylim(0, 82)
    ax_left.set_ylabel("Skuteczność dryblingów (%)", fontsize=10.5, fontweight="bold", color="#1e293b")
    total_attempts = int(overall_thirds_df["attempts"].sum())
    ax_left.set_title(f"Cały turniej (N = {total_attempts} prób)", fontsize=12, fontweight="bold", color="#0f172a", pad=12)
    ax_left.grid(axis="y", linestyle=":", alpha=0.55, color="#cbd5e1", zorder=0)

    # Prawy panel: topowi dryblerzy wg tercji
    ax_right.set_facecolor("#f8fafc")
    players = player_thirds_df["player_name"].drop_duplicates().tolist()
    y_base = np.arange(len(players))[::-1]
    offsets = {
        "Defensywna (0–40)": 0.24,
        "Środkowa (40–80)": 0.0,
        "Atakująca (80–120)": -0.24,
    }
    color_map = {
        "Defensywna (0–40)": "#0ea5e9",
        "Środkowa (40–80)": "#6366f1",
        "Atakująca (80–120)": "#f97316",
    }

    for third_name in thirds:
        sub = player_thirds_df[player_thirds_df["third"] == third_name].set_index("player_name").loc[players]
        y_coords = y_base + offsets[third_name]
        mask = sub["attempts"] > 0

        if mask.any():
            sub_valid = sub[mask]
            y_valid = y_coords[mask.to_numpy()]
            p_rates = sub_valid["success_rate"].to_numpy() * 100.0
            p_low = p_rates - sub_valid["ci_low"].to_numpy() * 100.0
            p_high = sub_valid["ci_high"].to_numpy() * 100.0 - p_rates

            ax_right.errorbar(
                p_rates,
                y_valid,
                xerr=[p_low, p_high],
                fmt="o",
                color=color_map[third_name],
                ecolor=color_map[third_name],
                elinewidth=1.8,
                capsize=4,
                markersize=6.5,
                label=third_name,
                zorder=3,
            )
            for y_c, (_, r) in zip(y_valid, sub_valid.iterrows()):
                ax_right.text(
                    min(102.5, r["ci_high"] * 100.0 + 1.5),
                    y_c,
                    f"{int(r['completed'])}/{int(r['attempts'])}",
                    va="center",
                    ha="left",
                    fontsize=7.8,
                    color="#334155",
                )
        else:
            # Nadal dodajemy wpis do legendy, jeśli wszystkie wartości były 0
            ax_right.errorbar([], [], xerr=[[], []], fmt="o", color=color_map[third_name], label=third_name)

        if (~mask).any():
            for y_c in y_coords[(~mask).to_numpy()]:
                ax_right.text(
                    1.5,
                    y_c,
                    "brak prób (0/0)",
                    va="center",
                    ha="left",
                    fontsize=7.6,
                    style="italic",
                    color="#64748b",
                )

    ax_right.set_yticks(y_base)
    ax_right.set_yticklabels([short_name(p) for p in players], fontsize=10, fontweight="semibold")
    ax_right.set_ylim(-0.6, len(players) - 0.35)
    ax_right.set_xlim(-2, 114)
    ax_right.set_xlabel("Skuteczność dryblingów (%) z 95% CI Wilsona", fontsize=10.5, fontweight="bold", color="#1e293b")
    ax_right.set_title("Czołowi dryblerzy (liczby obok = udane/próby)", fontsize=12, fontweight="bold", color="#0f172a", pad=26)
    ax_right.grid(axis="x", linestyle=":", alpha=0.55, color="#cbd5e1", zorder=0)
    ax_right.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=3,
        frameon=False,
        fontsize=8.6,
    )

    fig.suptitle(
        "MŚ 2022: Skuteczność dryblingów w tercjach boiska z 95% przedziałami ufności Wilsona",
        fontsize=14.5,
        fontweight="bold",
        color="#0f172a",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)
