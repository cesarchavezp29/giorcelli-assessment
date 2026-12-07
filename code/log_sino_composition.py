"""Sino-Soviet (RES 2026) composition of the 156 Projects vs Chinese sources, 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "HIST-sino-composition", "category": "3",
    "location": "RES 2026 pp. 7, 11 and Table 1: 'the initial discussions aimed at 156 civilian projects, the final number was 139'; 14.4% steel = 20 steel projects with 304 plants",
    "printed": "139 civilian projects, 20 steel projects (steel 45.1% of investment)",
    "calculation": ("Sina Finance 2021-03-29 (finance.sina.cn detail-ikknscsk3535354, secondary, read via fetch): 150 actually built; 44 defence, 20 metallurgy, "
                    "52 energy, 24 machinery, 10 chemical and light (sum 150). Zhao Xuejun (2021, Zhongguo jingjishi yanjiu no. 4, citing Dong Zhikai 1999; relayed by "
                    "research agent, not re-read): 150 implemented, 106 civilian, 44 defence, 7 iron and steel"),
    "result": ("Both sources put civilian projects at 150 - 44 = 106, not 139, and describe the 156 as including defence projects, not 156 civilian ones. The paper's 20 "
               "'steel' projects equal the metallurgy total (iron and steel plus non-ferrous), while Zhao counts 7 iron-and-steel projects. Neither source names Tangshan "
               "or Taiyuan steel projects, which the paper uses as examples (p. 8)"),
    "innocent_explanation": "the paper may count project agreements or sub-projects differently (139 approved 1952-57 per the figure note), and may use 'steel' loosely for metallurgy",
    "resolving_evidence": "the official project list (Dong Zhikai 1999 or the 1950-57 agreements) with sector by project; the authors' project-level file (package holds synthetic data only)",
})
