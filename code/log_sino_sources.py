"""Sino-Soviet (RES 2026) cited data sources vs independent dating, 2026-12-06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import log_finding
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "SRC-sino-steel-association", "category": "3",
    "location": "Online Appendix B2: 'Steel Association Reports (1949-2000). These reports, compiled yearly from 1949 to 2000, contain restricted data on all 94 Chinese firms ... 1,410 plants'",
    "printed": "main plant-level source: yearly Steel Association reports from 1949",
    "calculation": ("Douban record and University of Pittsburgh Chinese statistics guide: Zhongguo gangtie gongye wushinian shuzi huibian (Metallurgical Industry Press, "
                    "January 2003, ISBN 9787502431839), compiled by the China Iron and Steel Association under document Gangxie [2001] no. 165, parts on industry, region "
                    "and enterprise, 1949-1999. CISA founded January 1999 on the basis of the China Metallurgical Enterprise Management Association"),
    "result": ("The Steel Association Reports cited in the appendix have not been identified at the level of individual volumes or underlying plant records. A retrospective "
               "compilation published by CISA in 2003 covers enterprise statistics from 1949 and is a plausible lead for the cited source. The available bibliographic "
               "information does not establish whether it contains the plant-level variables (1,410 plants, machinery, worker types, inputs), coverage and yearly "
               "frequency the paper describes. History: a first version of this entry argued that CISA, founded in 1999, could not have compiled 1949 reports; that "
               "argument was withdrawn on 2026-12-06 because a successor body can compile or hold predecessors' records"),
    "innocent_explanation": "'Steel Association Reports' may be the authors' label for the CISA compilation or for ministry plant statistics held by CISA",
    "resolving_evidence": "Chinese titles of the cited reports and the underlying plant records; inspection of the 2003 compilation's enterprise part",
})
log_finding({
    "paper": "RES2026_SinoSoviet", "id": "SRC-sino-clark-visits", "category": "3",
    "location": "Paper p. 9: Clark's 'visit to China in the early 1960s' and quotes from Clark (1973, p. 11); Online Appendix B2: Clark 'visited ... Chinese steel plants ... in multiple trips between 1952 and 1993' and Clark (1995) data",
    "printed": "M. Gardner Clark visited Chinese steel plants from 1952 and in the early 1960s",
    "calculation": ("Catalogue record (TAMU): Clark, M. Gardner (Mills Gardner), 1917-, Development of China's steel industry and Soviet technical aid, Ithaca, "
                    "Cornell ILR, 1973, vii + 160 p. No biography, memorial statement or 1995 work by Clark located; HathiTrust full-text search refused automated access (403)"),
    "result": ("Not verified. US passports were not valid for travel to the PRC before 1971, so trips by a US economist in 1952 and the early 1960s would be "
               "exceptional and should be documented; a 1995 Clark data source and the quoted p. 11 passages could not be located"),
    "innocent_explanation": "Clark may have travelled under a special arrangement, or the visits may be those of another person cited as Clark",
    "resolving_evidence": "Clark (1973) p. 11 and preface; full reference for Clark (1995); Cornell faculty memorial statement for M. Gardner Clark",
})
