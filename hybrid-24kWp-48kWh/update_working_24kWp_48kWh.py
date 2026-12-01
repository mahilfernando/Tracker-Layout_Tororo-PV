"""Re-points the 20 kW / 48 kWh workings at the new system: 43 x 550 W (23.65 kWp), Deye SUN-20K-SG05LP3,
48 kWh LiFePO4 (3 x 16 kWh). Adds the financial summary under the new quotation and points Payback at it.
Usage: python3 update_working_24kWp_48kWh.py <in.xlsx> <out.xlsx>"""
import sys
from copy import copy
from openpyxl import load_workbook
from openpyxl.styles import Font

wb = load_workbook(sys.argv[1])
inp, q, pv, bess, pb = wb["Inputs"], wb["Quotation Include VAT & WHT"], wb["PV & Energy"], wb["BESS Sizing"], wb["Payback"]

# ---- Inputs ----
inp["A1"] = " 24 kWp / 48 kWh Deye hybrid "
inp["B6"] = 43; inp["D6"] = "Jinko 550 W N-type bifacial (from Tororo stock)"
inp["B7"] = 550
inp["B9"] = "=B6/B8"; inp["D9"] = "43 modules over 3 groups (15 + 14 + 14) – confirm string layout against the Deye MPPT inputs"
inp["B11"] = 3; inp["D11"] = "48 kWh LiFePO4 BESS, 51.2 V – 3 × 16 kWh rack modules"
inp["B12"] = 16
inp["B13"] = 0.9; inp["D13"] = "LiFePO4 rack, 90 % daily DoD (confirm with the battery datasheet)"
inp["D14"] = "Deye SUN-20K-SG05LP3 battery → AC (confirm with datasheet)"
inp["A5"] = "Inverter AC rating"; inp["D5"] = "Deye SUN-20K-SG05LP3-EU, 20 kW 3-phase hybrid"
# ---- PV & Energy ----
pv["A6"] = "Module area (2.278 x 1.134 m)"; pv["B6"] = "=Inputs!$B$6*2.278*1.134"
# ---- BESS ----
bess["D6"] = "LiFePO4 rack usable share (Inputs B13)"

# ---- Quotation block (rows 29-40): link loads ----
q["E30"] = "='House Loads'!$M$23"; q["E30"].number_format = "0.0"
q["G30"] = "='House Loads'!$F$21"; q["G30"].number_format = "0.0"

# ---- Financial summary under the new quotation (copy styles from rows 16-25) ----
def style(src, dst):
    s, d = q[src], q[dst]
    d.font, d.fill, d.border, d.alignment, d.number_format = copy(s.font), copy(s.fill), copy(s.border), copy(s.alignment), s.number_format
H = 43
for col in "ABCDEFG": style(f"{col}16", f"{col}{H}")
q[f"A{H}"] = "Financial summary (indicative) – 24 kWp / 48 kWh"; q[f"F{H}"] = "Value"; q[f"G{H}"] = "Unit"
rows = [
    ("Daytime load supplied by PV", "='House Loads'!$J$23*365", "kWh/yr", 17, "#,##0"),
    ("Night load supplied by battery (capped at usable battery energy)",
     "=MIN('House Loads'!$K$23,'BESS Sizing'!$B$8*Inputs!$B$13*Inputs!$B$14)*365", "kWh/yr", 17, "#,##0"),
    ("Whole-house energy supplied by the system", f"=F{H+1}+F{H+2}", "kWh/yr", 17, "#,##0"),
    ("Annual savings", f"=F{H+3}*Inputs!$B$17", "UGX", 18, "#,##0"),
    ("Annual savings (USD)", f"=F{H+4}/Inputs!$B$18", "USD", 18, "#,##0"),
    ("Simple payback", f"=G40/F{H+4}", "years", 19, "0.0"),
    ("Savings over period (no escalation)", f"=F{H+4}*Inputs!$B$24", "UGX", 20, "#,##0"),
    ("25-year net benefit", f"=F{H+7}-G40", "UGX", 21, "#,##0"),
    ("Simple annual return", f"=F{H+4}/G40", "-", 22, "0%"),
    ("Net benefit / investment", f"=F{H+8}/G40", "x", 23, "0.0"),
    ("CO2 avoided per year", f"=F{H+3}*Inputs!$B$23/1000", "t", 24, "0.0"),
    ("Annual PV generation (reference)", "='PV & Energy'!$D$24", "kWh/yr", 25, "#,##0"),
]
for i, (lab, f, unit, src, fmt) in enumerate(rows, start=1):
    r = H + i
    for col in "ABCDEFG": style(f"{col}{src}", f"{col}{r}")
    q[f"A{r}"] = lab; q[f"F{r}"] = f; q[f"G{r}"] = unit; q[f"F{r}"].number_format = fmt
n = H + len(rows) + 1
q[f"A{n}"] = ("Notes: tariff UGX 779.4/kWh (UEDCL domestic), no escalation. Night supply capped at usable battery energy "
              "(48 kWh × DoD × inverter efficiency); any shortfall comes from the grid. Battery replacement (≈ year 12–15) and O&M not included. "
              "Jinko modules supplied from Tororo stock at no cost.")
q[f"A{n}"].font = Font(name="Arial", size=9, italic=True, color="FF5B6673")

# ---- Payback sheet -> new quotation ----
pb["B4"] = "=-'Quotation Include VAT & WHT'!$G$40"
for r in range(5, 30): pb[f"B{r}"] = f"='Quotation Include VAT & WHT'!$F${H+4}"
pb["C31"] = f"='Quotation Include VAT & WHT'!$F${H+6}"
pb["A1"] = "Cumulative cash position over 25 years (UGX) – 24 kWp / 48 kWh Deye system"
pb["A32"] = "Year 0 = total system cost (Deye quotation); savings flat (no tariff increase, maintenance and battery replacement excluded)."
wb.save(sys.argv[2]); print("saved", sys.argv[2])
