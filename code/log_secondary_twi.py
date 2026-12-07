import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from checks import log_finding
SRC = "Dooley, C.R. (1945) The Training Within Industry Report 1940-1945, War Manpower Commission (the paper's own source). Page images 08_history/secondary/img/twi_pdf19.png (p.7), twi_pdf25.png (p.13), twi_pdf67.png (p.55), twi_pdf68.png (p.58); full text 08_history/secondary/twi_report_1945.txt (govinfo)"
log_finding({"paper": "JPE2022_TWI", "id": "SEC-subdistricts", "category": "2",
    "location": "JPE 2022 PDF p.7: 'divided each district into smaller geographical units, which we call subdistricts, headed by resident representatives. In total, they created 364 subdistricts (Dooley 1945, 7)'; Fig. 1 notes",
    "printed": "364 subdistricts headed by resident representatives, cited to Dooley 1945 p.7",
    "calculation": SRC + ". p.7 describes only the 22 districts and their offices, no sub-units and no number 364. p.13: the position of resident representative 'was established officially in all districts' in 1944, and resident representatives were kept in 'more than fifty industrial areas'. govinfo text, section on WMC area training councils: 22 district headquarters and 51 resident representatives. The word 'subdistrict' does not occur in the report text",
    "result": "the cited page does not support the claim; the report's own count of resident-representative areas (about 50, from 1944) is far below 364 units operating from 1940",
    "innocent_explanation": "authors built their own sub-units from NARA monthly records (the paper says 'which we call subdistricts') and the page citation is wrong",
    "resolving_evidence": "NARA RG 211 TWI monthly reports cited in the paper; JPE replication package subdistrict identifiers"})
log_finding({"paper": "JPE2022_TWI", "id": "SEC-delivery", "category": "2",
    "location": "JPE 2022 PDF pp.3, 10-11: training delivered by TWI instructors trained in one J-module, returning to their subdistrict and visiting applicant firms in application order; instructor shortages determine who is trained (identifying variation)",
    "printed": "'each instructor was trained to teach only one J-module (Dooley 1945, 58)'",
    "calculation": SRC + ". p.58: specialization of trainers was 'an emergency measure and disappeared with time'; 'By 1943, TWI insisted that company men be used if at all possible'; state-paid trainers were restricted to small companies or remote plants; certificates were redesigned as 'companies began to use their own trainers rather than itinerant trainers'. McNutt foreword and section Trainers for the TWI Programs (govinfo text): 23,367 trainers were prepared, 67% trained only in their own plants. p.55: staff were given 'sales quotas' for management agreements",
    "result": "the primary source the paper cites describes in-plant delivery by the firm's own certified trainers and demand-side promotion, not rationing of itinerant single-module instructors across applicants in application order through 1945",
    "innocent_explanation": "the paper's mechanism may describe the 1941-42 launch phase or small firms served by state-paid trainers",
    "resolving_evidence": "NARA RG 211 TWI monthly records: who conducted the sessions for applicant firms that were never trained; replication package"})
print("ok")
