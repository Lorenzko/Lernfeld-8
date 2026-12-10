# Einmalig installieren: pip install psutil
# muss vorher einmal Manuell auf der VM gemacht werden  
import psutil

ram = psutil.virtual_memory()

print(f"Gesamt:     {ram.total / 1024**3:.2f} GB")
print(f"Verfügbar:  {ram.available / 1024**3:.2f} GB")
print(f"Belegt:     {ram.used / 1024**3:.2f} GB")
print(f"Auslastung: {ram.percent} %")