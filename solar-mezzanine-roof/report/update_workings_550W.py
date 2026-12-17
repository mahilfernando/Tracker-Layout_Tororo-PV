"""Switch the Marriott workings from 299 x 620 W to 299 x 550 W (Jinko Tiger Neo N-type bifacial, JKM550N-72HL4-BDV),
with roof dimensions from the site visit (Dec 2026). Usage: python3 update_workings_550W.py <xlsx>"""
import sys
from openpyxl import load_workbook
p = sys.argv[1]; wb = load_workbook(p); i = wb["Inputs"]
i["A10"] = "PV module (Jinko Tiger Neo 550 Wp N-type bifacial, JKM550N-72HL4-BDV – confirm with datasheet)"
for a, v in {"B11": 550, "B12": 2278, "B13": 1134, "B14": 32, "B15": 50.27, "B16": 41.58, "B17": 13.98, "B18": 13.23}.items(): i[a] = v
i["D15"] = "Jinko JKM550N-72HL4-BDV datasheet (Voc, Vmp, Imp); Isc approx. – confirm"
# roof from the site visit: 28.9 m wide; upper block 15.7 m; lower block 24.6 m (duct inside – PV zone kept at 22.75 m)
i["B25"] = 28900; i["D25"] = "Site visit Dec 2026: 28.9 m"
i["B26"] = 15700; i["D26"] = "Site visit Dec 2026: 15.7 m"
i["D27"] = "Site visit: lower block 24.6 m incl. duct – PV zone kept at 22.75 m (duct clear)"
i["B32"] = 1378; i["D32"] = "28.9 m roof – 23 columns leave 1.38 m on the east side"
# specific yield from the PVsyst run (simulated 185.38 kWp); generation now scales with the 550 W kWp
i["B62"] = "=Generation!I22/185.38"
i["D62"] = "PVsyst V8.1.8 VC0 (185.38 kWp, 620 W) specific yield, applied to 164.45 kWp of 550 W panels – re-run PVsyst to confirm"
b = wb["BOQ"]; b["B4"] = "PV modules, 550 Wp "
# structure: supplier quote is for the same 7 tables -> keep it as a lot, not per Wp
b["C6"] = 1; b["D6"] = "lot"; b["E6"] = "=Structure!G29"
for ws, a, old, new in ((wb["Summary"], "A2", "185.4 kWp", "164.45 kWp"), (wb["Structure"], "A2", "185.4 kWp", "164.45 kWp")):
    if isinstance(ws[a].value, str): ws[a] = ws[a].value.replace(old, new)
e = wb["DC & AC Earthing System"]
e["F16"] = "=G16*Layout!$B$28*1000"; e["F18"] = "=F15/(Layout!$B$28*1000)"; e["F42"] = "=F41/(Layout!$B$28*1000)"
wb.save(p); print("saved", p)
