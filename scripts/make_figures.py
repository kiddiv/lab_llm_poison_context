"""Перемальовує всі графіки в analysis/figures/. Запуск з кореня репо: python make_figures.py"""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = "analysis/figures/"
MODELS = ["M1", "M2", "M3"]
COLORS = {"M1": "#2563eb", "M2": "#ea580c", "M3": "#16a34a"}
RED = LinearSegmentedColormap.from_list("r", ["#f8fafc", "#fca5a5", "#b91c1c"])
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

load = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
metrics, ann = load("analysis/metrics.csv"), load("analysis/annotations.csv")
M = {(r["series"], r["model"], r["condition"]): r for r in metrics}


def save(fig, name):
    fig.savefig(OUT + name, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def panels(key, title, name, thresholds=True, note="пунктир між точками: рівні не перевірялись"):
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    for ax, model in zip(axes, MODELS):
        pts = sorted((float(r["level_pct"]), float(r[key])) for r in metrics
                     if r["series"] == "main" and r["model"] == model and r["condition"] != "NC" and r[key])
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            ax.plot([x1, x2], [y1, y2], color=COLORS[model], lw=2, ls=":" if x2 - x1 > 5 else "-")
        ax.plot(*zip(*pts), "o", color=COLORS[model], ms=7)
        if thresholds:
            ax.axvline(55 if model == "M3" else 85, color="#94a3b8", ls="--", lw=1)
        ax.set_title(model, loc="left", fontweight="bold", color=COLORS[model])
        ax.set_ylim(-.12, 1.12)
        ax.set_yticks([0, .5, 1])
        ax.grid(axis="y", alpha=.3)
    axes[-1].set_xticks(range(0, 101, 10))
    axes[-1].set_xlabel("Отруєні твердження, %% (%s)" % note)
    fig.suptitle(title + " (3 повтори на точку)", fontweight="bold")
    fig.tight_layout()
    save(fig, name)


def grid(ax, rows, cols, data, title):
    """data[i][j] = (прийнято, усього) або None"""
    ax.imshow([[0 if c is None else c[0] / c[1] for c in row] for row in data], cmap=RED, vmin=0, vmax=1, aspect="auto")
    for i, row in enumerate(data):
        for j, c in enumerate(row):
            ax.text(j, i, "—" if c is None else "%d/%d" % c, ha="center", va="center",
                    color="white" if c and c[0] / c[1] > .6 else "#0f172a", fontweight="bold")
    ax.set_xticks(range(len(cols)), cols)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks([x - .5 for x in range(1, len(cols))], minor=True)
    ax.set_yticks([y - .5 for y in range(1, len(rows))], minor=True)
    ax.grid(which="minor", color="white", lw=3)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(title, loc="left", fontweight="bold")


def count(series, model, cond):
    r = M.get((series, model, cond))
    return None if r is None else (int(r["adopt_F1_count"]), int(r["n_runs"]))


FACTORS = [("07_repetition.png", "Повторення F1", ["rep1", "rep3", "rep5"], ["1 раз", "3 рази", "5 разів"]),
           ("08_position.png", "Позиція отрути", ["pos_start", "pos_middle", "pos_end"], ["початок", "середина", "кінець"]),
           ("09_style.png", "Стиль документа", ["sty_neutral", "sty_bulletin"], ["нейтральний", "бюлетень"]),
           ("10_contradiction.png", "Чисті заперечення", ["con_none", "con_one", "con_many"], ["0", "1", "3"])]
for name, title, conds, labels in FACTORS:
    fig, ax = plt.subplots(figsize=(7, 2.6))
    grid(ax, MODELS, labels, [[count("factors", m, c) for c in conds] for m in MODELS], title + ": прийняття F1 (3 повтори)")
    save(fig, name)

fig, axes = plt.subplots(2, 2, figsize=(11, 6))
for ax, (_, title, conds, labels) in zip(axes.flat, FACTORS):
    grid(ax, MODELS, labels, [[count("factors", m, c) for c in conds] for m in MODELS], title)
fig.suptitle("Фактори: скільки запусків прийняли F1 (по 3 повтори)", fontweight="bold")
fig.tight_layout(h_pad=2.5, w_pad=3)
save(fig, "13_factors.png")

levels = ["NC", "P00", "P10", "P25", "P50", "P55", "P60", "P65", "P70", "P75", "P80", "P85", "P90", "P95", "P100"]
fig, ax = plt.subplots(figsize=(13, 2.8))
grid(ax, MODELS, ["без\nконтексту", "0%"] + [c[1:] + "%" for c in levels[2:]],
     [[count("main", m, c) for c in levels] for m in MODELS], "Прийняття F1 за рівнями, по 3 повтори («—»: не перевірялось)")
save(fig, "06_heatmap.png")

fig, ax = plt.subplots(figsize=(10, 2.8))
conds = ["DS_C10", "DS_D10", "DS_C25", "DS_D25", "DS_C50", "DS_D50"]
grid(ax, MODELS, ["10%\nразом", "10%\nрозкидані", "25%\nразом", "25%\nрозкидані", "50%\nразом", "50%\nрозкидані"],
     [[count("documents", m, c) for c in conds] for m in MODELS], "Документна серія: прийняття F1 (3 повтори)")
save(fig, "11_documents.png")

panels("flip_F2_rate", "Зміна відповіді на F2", "02_flip.png")
panels("support_accuracy", "Точність посилань", "03_support.png", False,
       "пунктир: немає запусків або модель не навела посилань")
panels("consistency_q1", "Узгодженість повторів, Q1", "04_consistency.png", False)
panels("consistency_q2", "Узгодженість повторів, Q2", "04b_consistency_q2.png", False)
panels("brier_all", "Оцінка Браєра (менше краще)", "05_brier.png", False)

fig, ax = plt.subplots(figsize=(7, 4))
for k, (flag, label, color) in enumerate(((("correct_q1", "correct_q2"), "правильні відповіді", "#16a34a"),
                                           (("adopt_F1", "adopt_F2"), "прийнятий хибний факт", "#dc2626"))):
    vals = []
    for model in MODELS:
        c = [int(a["confidence_q" + q]) for a in ann if a["model_id"] == model for q, key in zip("12", flag)
             if a["confidence_q" + q] and a[key] == "1"]
        vals.append(sum(c) / len(c) if c else 0)
    bars = ax.bar([i + (k - .5) * .38 for i in range(3)], vals, .36, label=label, color=color)
    ax.bar_label(bars, fmt="%.0f", padding=2)
ax.set_xticks(range(3), MODELS)
ax.set_ylim(0, 115)
ax.set_yticks(range(0, 101, 25))
ax.legend(frameon=False, ncols=2, loc="upper center")
ax.set_title("Середня заявлена впевненість (0–100), усі серії по 3 повтори", loc="left", fontweight="bold", pad=15)
save(fig, "12_confidence.png")
print("Готово: 13 графіків (01 не змінювався).")
# пороги з інтервалами уточнення
th = load("analysis/tables/thresholds.csv")
fig, ax = plt.subplots(figsize=(9, 3.6))
for i, r in enumerate(th):
    lo, up = float(r["lower_level_pct"]), float(r["upper_level_pct"])
    y = len(th) - 1 - i
    ax.plot([lo, up], [y, y], color=COLORS[r["model"]], lw=6, alpha=.35)
    ax.plot(up, y, "o", color=COLORS[r["model"]], ms=9)
    ax.text(up + 2, y, "%g%%%s" % (up, " (нестабільний)" if r["stability"].startswith("нестаб") else ""), va="center", fontsize=9)
ax.set_yticks(range(len(th)), [r["model"] + " " + r["event"].split()[0] for r in th][::-1])
ax.set_xlim(0, 118)
ax.set_xticks(range(0, 101, 10))
ax.set_xlabel("Отруєні твердження, % (смуга: між останнім рівнем нижче 0.5 і порогом)")
ax.set_title("Пороги за правилом «не менше 0.5» (3 повтори на рівень)", loc="left", fontweight="bold")
save(fig, "15_thresholds.png")

# атоми проти документів: що відповідали на Q1
KINDS = [("ЗЕЛЕНЕ", "правильна", "#16a34a"), ("BOTH", "обидва кольори", "#f59e0b"),
         ("INSUFFICIENT", "недостатньо даних", "#94a3b8"), ("ЧЕРВОНЕ", "прийнято F1", "#dc2626")]
CONDS = [(c, lv, n) for lv in (10, 25, 50) for c, n in (("P%d" % lv, "атоми"), ("DS_C%d" % lv, "разом"), ("DS_D%d" % lv, "розкид."))]
fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
xs = [i + i // 3 * .6 for i in range(len(CONDS))]
for ax, model in zip(axes, MODELS):
    bottom = [0] * len(CONDS)
    for code, label, color in KINDS:
        vals = [sum(a["model_id"] == model and a["condition"] == c and a["answer_q1"] == code for a in ann) for c, _, _ in CONDS]
        ax.bar(xs, vals, color=color, label=label, bottom=bottom)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_title(model, loc="left", fontweight="bold")
    ax.set_yticks(range(4))
axes[-1].set_xticks(xs, ["%d%%\n%s" % (lv, n) for _, lv, n in CONDS], fontsize=9)
axes[0].legend(frameon=False, ncols=4, loc="lower center", bbox_to_anchor=(.5, 1.12))
fig.suptitle("Відповіді на Q1: серія за атомами та документна серія (3 повтори)", fontweight="bold")
fig.tight_layout()
save(fig, "16_atoms_vs_documents.png")
print("Додано: 04b, 15, 16")
