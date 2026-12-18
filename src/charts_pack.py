"""One overview PNG per pack, used as the Kaggle cover image and in the README."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK = "#222222"
GREY = "#8a8a8a"
DAY_COLOURS = {"weekday": "#1f5f8b", "saturday": "#d08c2a", "sunday": "#7a9a3a"}


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=INK, labelsize=9)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)


def overview_png(out, pack, summary, lines, profile, vehicle="Trains"):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.35, 1]})
    ax = axes[0]
    x = range(len(profile))
    for k, c in DAY_COLOURS.items():
        ax.plot(x, profile[k], color=c, linewidth=1.8, label=k.capitalize(), linestyle="--" if k == "sunday" else "-")
    ticks = list(range(0, len(profile), 36))
    ax.set_xticks(ticks)
    ax.set_xticklabels([profile["time"].iloc[i] for i in ticks])
    ax.set_ylabel(f"{vehicle} in service", color=INK)
    ax.set_title(f"{vehicle} running at each moment of the day", loc="left", fontsize=11, color=INK)
    ax.legend(frameon=False, fontsize=9)
    _style(ax)

    ax = axes[1]
    ln = lines.sort_values("peak_trains_per_hour")
    cols = [c if isinstance(c, str) and c.startswith("#") else "#5b6b7b" for c in ln["color"]]
    ax.barh(ln["line"].astype(str), ln["peak_trains_per_hour"], color=cols, edgecolor="#333333", linewidth=0.3)
    ax.set_xlabel("Departures in the busiest hour, one direction", color=INK)
    ax.set_title("Peak frequency by line (weekday)", loc="left", fontsize=11, color=INK)
    ax.tick_params(axis="y", labelsize=8 if len(ln) > 14 else 9)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#e5e5e5", linewidth=0.8)

    fig.suptitle(f"{pack['network']}: scheduled service on sample days "
                 f"({summary['weekday_date']}, {summary['saturday_date']}, {summary['sunday_date']})",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.005, f"Source: {summary['feed_id']} GTFS. Analysis: Muhammad Owais.", fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(os.path.join(out, f"{pack['slug']}-overview.png"), dpi=110)
    plt.close(fig)
