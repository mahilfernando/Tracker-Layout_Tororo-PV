"""Dec-2026: module brand LONGi (Hi-MO 5 LR5-72HBD-550M, 550 Wp mono PERC bifacial) and +USD 3,000 on the inverter line."""
import openpyxl
P = "Kampala_Marriott_PV_Workings_P50_PVsyst.xlsx"
wb = openpyxl.load_workbook(P); i, b = wb["Inputs"], wb["BOQ"]
i["A10"] = "PV module (LONGi Hi-MO 5 LR5-72HBD-550M, 550 Wp mono PERC bifacial – confirm model with supplier)"
for a, v in {"B11": 550, "B12": 2256, "B13": 1133, "B14": 32.3, "B15": 49.80, "B16": 41.95, "B17": 13.99, "B18": 13.12,
             "B19": -0.00265, "B20": -0.0034}.items(): i[a] = v
i["D15"] = "LONGi LR5-72HBD-550M datasheet (STC)"; i["D16"] = i["D17"] = i["D18"] = "LONGi datasheet"
i["D19"] = "-0.265 %/°C (LONGi Hi-MO 5)"; i["D20"] = "≈ Pmax coefficient -0.34 %/°C"
b["B4"] = "PV modules, LONGi 550 Wp "
b["F5"] = "=ROUND(C5*E5,0)+3000"; b["G5"] = "incl. additional inverter cost USD 3,000"
wb.save(P)
