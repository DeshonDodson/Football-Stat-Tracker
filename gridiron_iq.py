import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

CHERRY = "#810B30"
WHITE = "#FFFFFF"

file = Path(__file__).with_name("nfl_stats.csv")
data = pd.read_csv(file, low_memory=False)
data = data[data["season_type"] == "REG"].copy()

stats = {
    "def_tackles_solo": "Solo Tackles",
    "def_sacks": "Sacks",
    "def_tackles_for_loss": "TFL",
    "def_qb_hits": "QB Hits",
    "def_interceptions": "INT",
    "def_fumbles_forced": "Forced Fumbles"
}

teams = sorted(data["team"].dropna().unique())

for column in stats:
    data[column] = pd.to_numeric(
        data[column], errors="coerce"
    ).fillna(0)

season = data.groupby(
    ["player_id", "player_display_name", "team"],
    as_index=False
)[list(stats)].sum()

season = season[
    season[list(stats)].sum(axis=1) > 0
]

current = season.copy()

def update_table(event=None):
    global current

    current = season.copy()
    team = team_box.get()
    search = search_box.get().strip()

    if team != "All Teams":
        current = current[current["team"] == team]

    if search:
        current = current[
            current["player_display_name"].str.contains(
                search, case=False, na=False, regex=False
            )
        ]

    metric = metric_box.get()
    column = next(k for k, v in stats.items()
                  if v == metric)

    current = current.sort_values(
        column, ascending=False
    )

    for item in table.get_children():
        table.delete(item)

    for index, player in current.iterrows():
        values = [
            player["player_display_name"],
            player["team"]
        ]

        for column in stats:
            values.append(f"{player[column]:g}")

        table.insert(
            "", "end",
            iid=str(index),
            values=values
        )

    results.config(
        text=f"{len(current)} Player Results"
    )

def player_graph():
    selected = table.selection()

    if len(selected) != 1:
        messagebox.showinfo(
            "Select Player",
            "Select exactly one player."
        )
        return

    player = season.loc[int(selected[0])]

    labels = list(stats.values())
    values = [player[column] for column in stats]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(labels, values, color=CHERRY)
    plt.bar_label(bars, fmt="%g")

    plt.title(
        f"{player['player_display_name']} - "
        f"{player['team']} | 2025 Season"
    )

    plt.ylabel("Season Total")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.show(block=False)

def compare_players():
    selected = table.selection()

    if len(selected) < 2 or len(selected) > 5:
        messagebox.showinfo(
            "Compare Players",
            "Select 2 to 5 players using Command + Click."
        )
        return

    players = season.loc[
        [int(item) for item in selected]
    ]

    comparison = players[list(stats)].copy()

    comparison.index = (
        players["player_display_name"]
        + " (" + players["team"] + ")"
    )

    comparison.columns = list(stats.values())

    comparison.T.plot(
        kind="bar",
        figsize=(11, 6),
        color=[
            CHERRY, "#555555", "#D4AF37",
            "#245A81", "#23856D"
        ]
    )

    plt.title("NFL Defensive Player Comparison")
    plt.ylabel("Season Total")
    plt.xticks(rotation=20)
    plt.legend(title="Players")
    plt.tight_layout()
    plt.show(block=False)

def top_leaders():
    metric = metric_box.get()

    column = next(k for k, v in stats.items()
                  if v == metric)

    league = season.groupby(
        ["player_id", "player_display_name"],
        as_index=False
    )[list(stats)].sum()

    leaders = league.nlargest(10, column)
    leaders = leaders.sort_values(column)

    plt.figure(figsize=(10, 6))

    bars = plt.barh(
        leaders["player_display_name"],
        leaders[column],
        color=CHERRY
    )

    plt.bar_label(bars, fmt="%g", padding=3)
    plt.margins(x=0.15)
    plt.title(f"2025 NFL Top 10 - {metric}")
    plt.xlabel(metric)
    plt.tight_layout()
    plt.show(block=False)

def reset_filters():
    team_box.set("All Teams")
    search_box.delete(0, tk.END)
    metric_box.set("Sacks")
    update_table()

root = tk.Tk()
root.title("Gridiron IQ - NFL Analytics")
root.geometry("1100x700")
root.configure(bg=CHERRY)

tk.Label(
    root,
    text="GRIDIRON IQ",
    font=("Arial", 36, "bold"),
    bg=CHERRY,
    fg=WHITE
).pack(pady=15)

tk.Label(
    root,
    text="2025 NFL Defensive Analytics Dashboard",
    font=("Arial", 18),
    bg=CHERRY,
    fg=WHITE
).pack()

tk.Label(
    root,
    text=f"{len(teams)} NFL Teams | Regular Season",
    font=("Arial", 14),
    bg=CHERRY,
    fg=WHITE
).pack(pady=10)

controls = tk.Frame(root, bg=CHERRY)
controls.pack(pady=10)

tk.Label(
    controls, text="Team:",
    bg=CHERRY, fg=WHITE
).grid(row=0, column=0, padx=5)

team_box = ttk.Combobox(
    controls,
    values=["All Teams"] + teams,
    state="readonly",
    width=14
)

team_box.set("All Teams")
team_box.grid(row=0, column=1, padx=5)
team_box.bind("<<ComboboxSelected>>", update_table)

tk.Label(
    controls, text="Search:",
    bg=CHERRY, fg=WHITE
).grid(row=0, column=2, padx=5)

search_box = ttk.Entry(controls, width=20)
search_box.grid(row=0, column=3, padx=5)
search_box.bind("<KeyRelease>", update_table)

tk.Label(
    controls, text="Rank By:",
    bg=CHERRY, fg=WHITE
).grid(row=0, column=4, padx=5)

metric_box = ttk.Combobox(
    controls,
    values=list(stats.values()),
    state="readonly",
    width=15
)

metric_box.set("Sacks")
metric_box.grid(row=0, column=5, padx=5)
metric_box.bind("<<ComboboxSelected>>", update_table)

buttons = tk.Frame(root, bg=CHERRY)
buttons.pack(pady=10)

ttk.Button(
    buttons,
    text="Player Graph",
    command=player_graph
).grid(row=0, column=0, padx=8)

ttk.Button(
    buttons,
    text="Compare Players",
    command=compare_players
).grid(row=0, column=1, padx=8)

ttk.Button(
    buttons,
    text="NFL Top 10",
    command=top_leaders
).grid(row=0, column=2, padx=8)

ttk.Button(
    buttons,
    text="Reset Filters",
    command=reset_filters
).grid(row=0, column=3, padx=8)

results = tk.Label(
    root,
    text="",
    bg=CHERRY,
    fg=WHITE,
    font=("Arial", 14)
)
results.pack(pady=5)

columns = (
    "Player", "Team", "Solo Tackles",
    "Sacks", "TFL", "QB Hits",
    "INT", "Forced Fumbles"
)

table_frame = tk.Frame(root)
table_frame.pack(
    fill="both", expand=True,
    padx=20, pady=15
)

style = ttk.Style()
style.configure("Treeview", rowheight=28)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="extended"
)

for column in columns:
    table.heading(column, text=column)
    table.column(column, width=85, anchor="center")

table.column("Player", width=190)
table.column("Forced Fumbles", width=110)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)

table.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
table.pack(side="left", fill="both", expand=True)

tk.Label(
    root,
    text="Data Source: NFLverse | Gridiron IQ",
    bg=CHERRY,
    fg=WHITE,
    font=("Arial", 11)
).pack(pady=8)

update_table()

root.mainloop()
