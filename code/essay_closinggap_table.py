"""Image of the two summary-statistics tables side by side for the essay (same numbers as Table 3 of the technical document)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROWS = [("Plants", ["2.61", "0.73", "1", "4"], ["2.61", "0.73", "1", "4"]), ("Employees", ["118.26", "8.90", "65", "170"], ["618.26", "98.90", "265", "970"]),
        ("Foundation year", ["1923", "2.03", "1916", "1930"], ["1923", "2.03", "1916", "1930"]), ("Sales", ["10.05", "3.41", "8.95", "24.15"], ["90.00", "0.01", "89.95", "90.05"]),
        ("TFP", ["4.09", "0.37", "3.30", "4.74"], ["4.09", "0.37", "3.30", "4.74"]), ("ROA", ["0.07", "0.01", "0.05", "0.09"], ["0.07", "0.01", "0.05", "0.09"])]
plt.rcParams.update({"font.family": "Georgia", "font.size": 11})
fig = plt.figure(figsize=(10.4, 4.75)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(4.75, 0); ax.axis("off")
XA = [0.27, 0.36, 0.45, 0.54]; XB = [0.67, 0.76, 0.85, 0.94]
ax.text(0.405, 0.35, "US host firms, 1951", ha="center", fontweight="bold"); ax.text(0.405, 0.62, "Manchester School (2024), Table 1, 2,638 firms", ha="center", fontsize=9, color="#555")
ax.text(0.805, 0.35, "US war contractors, 1939", ha="center", fontweight="bold"); ax.text(0.805, 0.62, "JPE (2022), Appendix Table A15, 11,536 firms", ha="center", fontsize=9, color="#555")
for xs in (XA, XB):
    for x, h in zip(xs, ["Mean", "SD", "Min", "Max"]): ax.text(x, 1.05, h, ha="center", fontsize=10, color="#333")
ax.plot([0.01, 0.99], [1.28, 1.28], color="#333", lw=1)
y = 1.62
for name, a, b in ROWS:
    same = a == b
    if same: ax.add_patch(plt.Rectangle((0.005, y - 0.22), 0.99, 0.44, color="#f3e3c2", lw=0))
    ax.text(0.02, y, name, va="center")
    for xs, vals in ((XA, a), (XB, b)):
        for x, v in zip(xs, vals): ax.text(x, y, v, ha="center", va="center", fontweight="bold" if same else "normal", color="#7a1f1f" if same else "#222")
    y += 0.44
ax.plot([0.01, 0.99], [y - 0.2, y - 0.2], color="#333", lw=1)
ax.text(0.02, y + 0.08, "Shaded rows are identical in the two tables (sixteen cells).", fontsize=9.5, color="#555", va="center")
fig.savefig("D:/Giorcelli_Audit/16_essay/fig/closinggap_table.png", dpi=200, facecolor="white"); print("saved")
