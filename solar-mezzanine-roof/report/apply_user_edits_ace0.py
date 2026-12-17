"""Apply the user's Dec-2026 cost edits (uploaded workbook) onto the 550 W workbook."""
import openpyxl
P = "Kampala_Marriott_PV_Workings_P50_PVsyst.xlsx"
wb = openpyxl.load_workbook(P)
b, e = wb["BOQ"], wb["DC & AC Earthing System"]
# AC system: lump sum, cable from Tororo PV spares
b["E8"] = 6000; b["F8"] = 6000
b["F11"] = "=E11*C11+1000"
b["G15"] = "30 % margin (internal)"
e["B35"] = "Cable 4C × 120 mm² CU XLPE/SWA (ACCP → MLVS)"
e["C35"] = 300; e["E35"] = None; e["F35"] = 6000
e["G35"] = "Avaiable Spares at tororo PV./ Cable 4C × 150 mm² cu XLPE/SW USD.106/m"
e["K35"] = "=355000/4100"; e["K36"] = "=436000/4100"
e["E36"] = None
e["G36"] = "Not Reruired, XLPE armored can use for earthing from one side"
wb.save(P)
# 30 % margin (client decision, 17-Dec-2026)
wb = openpyxl.load_workbook(P); wb["BOQ"]["H15"] = "=H14*30%"; wb.save(P)
