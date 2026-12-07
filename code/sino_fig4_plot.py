"""Plot the Figure 4 identity check: regression coefficients vs differences of the paper's own single differences."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
df = pd.read_csv("D:/Giorcelli_Audit/22_sino_checks/fig4_series.csv").drop_duplicates(["panel", "series", "year"])
W = df.pivot_table(index="year", columns=["panel", "series"], values="b")
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3), sharey=True)
for a, (out, reg_kh, reg_ph, sd) in zip(ax[:2], [("Log output", "B", "A", "C"), ("Log TFPQ", "E", "D", "F")]):
    a.plot(W.index, W[(reg_kh, "know-how")], "-", color="#b0103a", lw=2, label=f"Panel {reg_kh}: know-how coefficient")
    a.plot(W.index, W[(sd, "know-how")] - W[(sd, "physical")], "--", color="#b0103a", lw=1.3, label=f"Panel {sd}: know-how minus physical")
    a.plot(W.index, W[(reg_ph, "physical")], "-", color="#0a7fb0", lw=2, label=f"Panel {reg_ph}: physical coefficient")
    a.plot(W.index, W[(sd, "physical")] - W[(sd, "no transfers")], "--", color="#0a7fb0", lw=1.3, label=f"Panel {sd}: physical minus none")
    a.set_title(f"{out}: coefficients vs own single differences"); a.axhline(0, color="gray", lw=.5); a.legend(fontsize=7.5, frameon=False); a.set_xlabel("Years since Soviet transfer")
for s, c in [("know-how", "#b0103a"), ("physical", "#0a7fb0"), ("no transfers", "#555")]:
    ax[2].plot(W.index, W[("C", s)], "-", color=c, lw=2, alpha=.5, label=f"Panel C (output): {s}")
    ax[2].plot(W.index, W[("F", s)], ":", color="black", lw=1.2)
ax[2].plot([], [], ":", color="black", label="Panel F (TFPQ), all three series")
ax[2].set_title("Single differences: output (C) vs TFPQ (F)"); ax[2].legend(fontsize=7.5, frameon=False); ax[2].set_xlabel("Years since Soviet transfer")
fig.suptitle("Giorcelli and Li (RES 2026), Figure 4, values recovered from the PDF's vector drawing", fontsize=11)
fig.tight_layout(); fig.savefig("D:/Giorcelli_Audit/22_sino_checks/fig4_identity.png", dpi=130); print("ok")
