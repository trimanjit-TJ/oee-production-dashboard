"""
OEE (Overall Equipment Effectiveness) Production Dashboard
Author: Trimanjit
Description: Simulates a 5-day production shift dataset, calculates OEE
             components (Availability, Performance, Quality), identifies
             loss categories, and generates charts for analysis.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings("ignore")

np.random.seed(42)

# ─── CONFIGURATION ────────────────────────────────────────────────────────────
DAYS = 5
SHIFTS_PER_DAY = 3
PLANNED_PRODUCTION_TIME = 480  # minutes per shift
IDEAL_CYCLE_TIME = 0.5         # minutes per unit
MACHINE_NAME = "CNC Assembly Line — Station 3"

# ─── SIMULATE PRODUCTION DATA ─────────────────────────────────────────────────
def simulate_shift_data():
    records = []
    shift_labels = ["Morning", "Afternoon", "Night"]
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri"]

    for day in range(DAYS):
        for shift_idx, shift in enumerate(shift_labels):
            # Randomize losses realistically
            unplanned_downtime = np.random.randint(15, 60)   # minutes
            planned_downtime   = np.random.randint(10, 30)   # changeover, breaks
            running_time       = PLANNED_PRODUCTION_TIME - unplanned_downtime - planned_downtime

            # Units
            total_units    = int(running_time / IDEAL_CYCLE_TIME * np.random.uniform(0.75, 0.95))
            defective_units = int(total_units * np.random.uniform(0.02, 0.08))
            good_units     = total_units - defective_units

            # OEE Components
            availability = running_time / PLANNED_PRODUCTION_TIME
            performance  = (total_units * IDEAL_CYCLE_TIME) / running_time if running_time > 0 else 0
            quality      = good_units / total_units if total_units > 0 else 0
            oee          = availability * performance * quality

            records.append({
                "Day":               day_names[day],
                "Shift":             shift,
                "Planned Time (min)":PLANNED_PRODUCTION_TIME,
                "Downtime (min)":    unplanned_downtime,
                "Running Time (min)":running_time,
                "Total Units":       total_units,
                "Good Units":        good_units,
                "Defective Units":   defective_units,
                "Availability":      round(availability, 4),
                "Performance":       round(performance, 4),
                "Quality":           round(quality, 4),
                "OEE":               round(oee, 4),
            })

    return pd.DataFrame(records)

# ─── OEE LOSS ANALYSIS ────────────────────────────────────────────────────────
def compute_losses(df):
    avg = df[["Availability", "Performance", "Quality", "OEE"]].mean()
    availability_loss = 1.0 - avg["Availability"]
    performance_loss  = avg["Availability"] - avg["Availability"] * avg["Performance"]
    quality_loss      = avg["Availability"] * avg["Performance"] - avg["OEE"]
    return avg, availability_loss, performance_loss, quality_loss

# ─── PLOTTING ─────────────────────────────────────────────────────────────────
NAVY   = "#1B3A6B"
TEAL   = "#1D9E75"
AMBER  = "#EF9F27"
RED    = "#E24B4A"
LGRAY  = "#F4F4F2"
DGRAY  = "#555555"

def plot_dashboard(df):
    fig = plt.figure(figsize=(16, 11), facecolor="white")
    fig.suptitle(
        f"OEE Production Dashboard  |  {MACHINE_NAME}",
        fontsize=16, fontweight="bold", color=NAVY, y=0.98
    )

    gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.52, wspace=0.38)

    avg, avail_loss, perf_loss, qual_loss = compute_losses(df)

    # ── KPI Cards (top row) ──────────────────────────────────────────────────
    kpis = [
        ("OEE",          avg["OEE"],          "%", NAVY,  "World class ≥ 85%"),
        ("Availability", avg["Availability"],  "%", TEAL,  "Target ≥ 90%"),
        ("Performance",  avg["Performance"],   "%", AMBER, "Target ≥ 95%"),
        ("Quality",      avg["Quality"],       "%", RED,   "Target ≥ 99%"),
    ]

    kpi_positions = [(0, 0), (0, 1), (0, 2), (1, 0)]
    axes_kpi = []
    for i, (pos, (label, val, unit, color, note)) in enumerate(zip(kpi_positions, kpis)):
        ax = fig.add_subplot(gs[pos[0], pos[1]])
        axes_kpi.append(ax)
        ax.set_facecolor(LGRAY)
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(color); spine.set_linewidth(2)
        ax.text(0.5, 0.72, label, ha="center", va="center",
                transform=ax.transAxes, fontsize=13, color=DGRAY, fontweight="bold")
        ax.text(0.5, 0.42, f"{val*100:.1f}{unit}", ha="center", va="center",
                transform=ax.transAxes, fontsize=26, color=color, fontweight="bold")
        ax.text(0.5, 0.16, note, ha="center", va="center",
                transform=ax.transAxes, fontsize=9, color=DGRAY)

    # ── OEE Trend Line (right of KPIs) ──────────────────────────────────────
    ax_trend = fig.add_subplot(gs[0:2, 2])
    shift_labels = [f"{r['Day']}\n{r['Shift'][:3]}" for _, r in df.iterrows()]
    oee_vals = df["OEE"].values * 100

    ax_trend.plot(range(len(oee_vals)), oee_vals, color=NAVY, linewidth=2.2, marker="o",
                  markersize=5, markerfacecolor="white", markeredgecolor=NAVY, markeredgewidth=1.5)
    ax_trend.axhline(y=85, color=TEAL, linestyle="--", linewidth=1.2, label="World class (85%)")
    ax_trend.fill_between(range(len(oee_vals)), oee_vals, alpha=0.08, color=NAVY)
    ax_trend.set_title("OEE Trend by Shift", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax_trend.set_ylabel("OEE (%)", fontsize=9, color=DGRAY)
    ax_trend.set_xticks(range(len(oee_vals)))
    ax_trend.set_xticklabels(shift_labels, fontsize=7, rotation=0)
    ax_trend.set_ylim(40, 100)
    ax_trend.legend(fontsize=8)
    ax_trend.grid(axis="y", linestyle="--", alpha=0.4)
    ax_trend.set_facecolor("white")
    for spine in ax_trend.spines.values():
        spine.set_edgecolor("#DDDDDD")

    # ── Loss Waterfall (middle left) ─────────────────────────────────────────
    ax_loss = fig.add_subplot(gs[1, 0:2])
    categories = ["Planned\nTime (100%)", "Availability\nLoss", "Performance\nLoss",
                  "Quality\nLoss", "OEE"]
    values = [100, avail_loss*100, perf_loss*100, qual_loss*100, avg["OEE"]*100]
    colors_bar = [NAVY, RED, AMBER, TEAL, NAVY]
    bars = ax_loss.bar(categories, values, color=colors_bar, edgecolor="white",
                       linewidth=1.2, width=0.55)
    for bar, val in zip(bars, values):
        ax_loss.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8,
                     f"{val:.1f}%", ha="center", va="bottom", fontsize=9,
                     fontweight="bold", color=DGRAY)
    ax_loss.set_title("OEE Loss Breakdown", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax_loss.set_ylabel("% of Planned Time", fontsize=9, color=DGRAY)
    ax_loss.set_ylim(0, 115)
    ax_loss.grid(axis="y", linestyle="--", alpha=0.4)
    ax_loss.set_facecolor("white")
    for spine in ax_loss.spines.values():
        spine.set_edgecolor("#DDDDDD")

    # ── Daily Average OEE Bar (bottom left) ─────────────────────────────────
    ax_daily = fig.add_subplot(gs[2, 0])
    daily_avg = df.groupby("Day")["OEE"].mean() * 100
    day_order = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    daily_avg = daily_avg.reindex(day_order)
    bar_colors = [TEAL if v >= 65 else AMBER if v >= 55 else RED for v in daily_avg.values]
    bars2 = ax_daily.bar(daily_avg.index, daily_avg.values, color=bar_colors,
                         edgecolor="white", linewidth=1, width=0.55)
    for bar, val in zip(bars2, daily_avg.values):
        ax_daily.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                      f"{val:.1f}%", ha="center", va="bottom", fontsize=9,
                      fontweight="bold", color=DGRAY)
    ax_daily.axhline(y=85, color=RED, linestyle="--", linewidth=1, label="Target 85%")
    ax_daily.set_title("Daily OEE Average", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax_daily.set_ylabel("OEE (%)", fontsize=9, color=DGRAY)
    ax_daily.set_ylim(0, 100)
    ax_daily.legend(fontsize=8)
    ax_daily.grid(axis="y", linestyle="--", alpha=0.4)
    ax_daily.set_facecolor("white")
    for spine in ax_daily.spines.values():
        spine.set_edgecolor("#DDDDDD")

    # ── Defect Rate by Shift (bottom center) ─────────────────────────────────
    ax_defect = fig.add_subplot(gs[2, 1])
    defect_rate = (df["Defective Units"] / df["Total Units"] * 100)
    ax_defect.plot(range(len(defect_rate)), defect_rate.values, color=RED,
                   linewidth=2, marker="s", markersize=5,
                   markerfacecolor="white", markeredgecolor=RED, markeredgewidth=1.5)
    ax_defect.axhline(y=defect_rate.mean(), color=AMBER, linestyle="--",
                      linewidth=1.2, label=f"Avg: {defect_rate.mean():.1f}%")
    ax_defect.set_title("Defect Rate by Shift", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax_defect.set_ylabel("Defect Rate (%)", fontsize=9, color=DGRAY)
    ax_defect.set_xticks(range(len(defect_rate)))
    ax_defect.set_xticklabels(shift_labels, fontsize=7)
    ax_defect.legend(fontsize=8)
    ax_defect.grid(axis="y", linestyle="--", alpha=0.4)
    ax_defect.set_facecolor("white")
    for spine in ax_defect.spines.values():
        spine.set_edgecolor("#DDDDDD")

    # ── Component Comparison Radar-style bar (bottom right) ──────────────────
    ax_comp = fig.add_subplot(gs[2, 2])
    components = ["Availability", "Performance", "Quality", "OEE"]
    comp_vals  = [avg["Availability"]*100, avg["Performance"]*100,
                  avg["Quality"]*100, avg["OEE"]*100]
    comp_colors = [TEAL, AMBER, RED, NAVY]
    bars3 = ax_comp.barh(components, comp_vals, color=comp_colors,
                         edgecolor="white", linewidth=1, height=0.5)
    ax_comp.axvline(x=85, color=DGRAY, linestyle="--", linewidth=1, label="85% target")
    for bar, val in zip(bars3, comp_vals):
        ax_comp.text(val + 0.5, bar.get_y() + bar.get_height()/2,
                     f"{val:.1f}%", va="center", fontsize=9,
                     fontweight="bold", color=DGRAY)
    ax_comp.set_title("OEE Component Summary", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax_comp.set_xlabel("Score (%)", fontsize=9, color=DGRAY)
    ax_comp.set_xlim(0, 110)
    ax_comp.legend(fontsize=8)
    ax_comp.grid(axis="x", linestyle="--", alpha=0.4)
    ax_comp.set_facecolor("white")
    for spine in ax_comp.spines.values():
        spine.set_edgecolor("#DDDDDD")

    # Footer
    fig.text(0.5, 0.01,
             f"Simulated data — {DAYS} production days × {SHIFTS_PER_DAY} shifts  |  "
             f"Ideal Cycle Time: {IDEAL_CYCLE_TIME} min/unit  |  "
             f"Planned Production Time: {PLANNED_PRODUCTION_TIME} min/shift",
             ha="center", fontsize=8, color=DGRAY)

    plt.savefig("/home/claude/oee_dashboard/oee_dashboard.png",
                dpi=180, bbox_inches="tight", facecolor="white")
    print("✅ Dashboard saved: oee_dashboard.png")
    plt.close()

# ─── PRINT SUMMARY REPORT ─────────────────────────────────────────────────────
def print_summary(df):
    avg, avail_loss, perf_loss, qual_loss = compute_losses(df)
    total_good   = df["Good Units"].sum()
    total_defect = df["Defective Units"].sum()
    total_down   = df["Downtime (min)"].sum()

    print("\n" + "="*55)
    print("  OEE PRODUCTION SUMMARY REPORT")
    print("="*55)
    print(f"  Machine     : {MACHINE_NAME}")
    print(f"  Period      : {DAYS} days × {SHIFTS_PER_DAY} shifts")
    print("-"*55)
    print(f"  OEE         : {avg['OEE']*100:.1f}%  (World class ≥ 85%)")
    print(f"  Availability: {avg['Availability']*100:.1f}%")
    print(f"  Performance : {avg['Performance']*100:.1f}%")
    print(f"  Quality     : {avg['Quality']*100:.1f}%")
    print("-"*55)
    print(f"  Total Good Units   : {total_good:,}")
    print(f"  Total Defects      : {total_defect:,}")
    print(f"  Total Downtime     : {total_down:,} min")
    print("-"*55)
    print("  LOSS ANALYSIS (% of planned time)")
    print(f"  Availability Loss  : {avail_loss*100:.1f}%  ← downtime")
    print(f"  Performance Loss   : {perf_loss*100:.1f}%  ← slow cycles")
    print(f"  Quality Loss       : {qual_loss*100:.1f}%  ← defects/rework")
    print("-"*55)
    # Root cause suggestions
    losses = {
        "Availability (downtime)": avail_loss,
        "Performance (slow cycles)": perf_loss,
        "Quality (defects)": qual_loss,
    }
    biggest_loss = max(losses, key=losses.get)
    print(f"\n  ROOT CAUSE PRIORITY:")
    print(f"  Largest loss → {biggest_loss}")
    if "Availability" in biggest_loss:
        print("  Recommended action: Conduct downtime Pareto analysis.")
        print("  Apply 5 Whys to top 3 failure codes. Review PM schedule.")
    elif "Performance" in biggest_loss:
        print("  Recommended action: Review speed losses and minor stoppages.")
        print("  Conduct time study to identify cycle time deviations.")
    else:
        print("  Recommended action: Run SPC control charts on defect types.")
        print("  Apply Ishikawa diagram to identify root cause of scrap.")
    print("="*55 + "\n")

# ─── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\nRunning OEE Production Dashboard...")
    df = simulate_shift_data()
    df.to_csv("/home/claude/oee_dashboard/oee_data.csv", index=False)
    print("✅ Shift data exported: oee_data.csv")
    print_summary(df)
    plot_dashboard(df)
    print("Done. Open oee_dashboard.png to view the full dashboard.\n")
