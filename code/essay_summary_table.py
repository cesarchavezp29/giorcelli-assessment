"""Summary table of the eleven papers as an image for the essay (Substack has no tables). Same content as Table 1 of the
technical document (principal finding and principal limitation), in the order of the essay."""
import textwrap, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROWS = [
 ("AER (2019)", "Productivity Program in Italy, retracted", "Historical discrepancies documented by Cantoni (2026), and values in the printed tables that cannot hold", "Firm-level records are not available"),
 ("Working paper (2024), under revision at QJE", "Wartime management training", "The scored admission exam is not corroborated by the official sources, dated statements are contradicted, and the tables and figures contain impossible values and repeated panels", "Applicant records were not located and there is no replication package"),
 ("JPE (2022)", "Training Within Industry", "The long-run estimates reproduce and survive tighter comparisons", "The official history does not describe the queue, and sales growth differs from Moody's for four matched firms, with the accounting definitions unverified"),
 ("JPE (2020)", "Copyright and opera", "The positive static association survives reconstruction with a smaller size, and the published event-study figure reproduces code with an additional restriction", "The dynamic evidence is imprecise and the legal reconstruction depends on scenarios"),
 ("JEH (2023)", "Marshall Plan", "The rebuilt instrument gives nearly identical estimates", "Identification is concentrated in five provinces, the grants are not traced, and one year of outcome data is mislabelled in the 25 provinces checked"),
 ("EJ (2023)", "Fiscal decentralization", "The two sources agree on most bombing locations and on total tonnage, and the revenue result is the most robust of the three", "The nursery and labour-force results are sensitive to municipality size and to the classification of targets"),
 ("JEEA (2020)", "STEM degrees", "The reform and the headline enrolment counts are corroborated", "The individual labour-market results cannot be tested"),
 ("JoEG (2022)", "Science and culture", "The word frequencies reproduce from the public corpus, and all but one slope of the main table reproduce within 0.003", "The timing of the break and the newer corpus give mixed evidence"),
 ("REStud (2026, forthcoming)", "Sino-Soviet transfers", "Printed steel output above national production, repeated figure panels, and standard errors shared with the TWI supplement in the first working-paper version", "The plant-level records are restricted"),
 ("Manchester School (2024)", "Productivity Program in Western Europe", "Sixteen summary statistics shared with the TWI appendix, one impossible standard deviation, and an observation count equal to the balanced-panel benchmark for the Italian firms alone", "No data or code, and a setting inherited from AER (2019)"),
 ("Working paper (2023)", "Public funding of the arts", "The appendix tables violate an accounting identity that the main table satisfies", "No data or code, and the counts of theatres and the definition of the treatment are unresolved"),
]
plt.rcParams.update({"font.family": "Georgia", "font.size": 10.5})
W = [26, 52, 42]; X = [0.012, 0.235, 0.63]; LH = 0.215
cells = [[textwrap.wrap(a, W[0]) + [""] if False else textwrap.wrap(a, W[0]), textwrap.wrap(f, W[1]), textwrap.wrap(l, W[2]), textwrap.wrap(b, W[0] + 4)] for a, b, f, l in ROWS]
heights = [max(len(c[0]) + len(c[3]), len(c[1]), len(c[2])) * LH + 0.2 for c in cells]
H = sum(heights) + 0.75
fig = plt.figure(figsize=(10.4, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(H, 0); ax.axis("off")
y = 0.2
for x, t in zip(X, ["Paper", "Main finding", "Main limitation"]): ax.text(x, y + 0.12, t, fontsize=11.5, fontweight="bold", va="center")
y += 0.42; ax.plot([0.008, 0.992], [y, y], color="#333333", lw=1.1)
for i, (c, h) in enumerate(zip(cells, heights)):
    if i % 2 == 0: ax.add_patch(plt.Rectangle((0.004, y), 0.992, h, color="#f4f1ea", lw=0))
    yy = y + 0.2
    for k, line in enumerate(c[0]): ax.text(X[0], yy + k * LH, line, fontweight="bold", va="center", color="#1f3a5f")
    for k, line in enumerate(c[3]): ax.text(X[0], yy + (len(c[0]) + k) * LH, line, va="center", color="#555555", fontsize=9.5)
    for k, line in enumerate(c[1]): ax.text(X[1], yy + k * LH, line, va="center")
    for k, line in enumerate(c[2]): ax.text(X[2], yy + k * LH, line, va="center")
    y += h
ax.plot([0.008, 0.992], [y, y], color="#333333", lw=1.1)
fig.savefig("D:/Giorcelli_Audit/16_essay/fig/summary_table.png", dpi=200, facecolor="white")
print("saved", round(H, 2))
