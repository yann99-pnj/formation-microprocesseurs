"""Suivre la pile pendant la factorielle."""
from lancer86 import PC
p = PC("03_factorielle.asm"); vus = []
def suivi(p, ip, taille):
    if p.lire(ip, 1, "CS")[0] == 0x55: vus.append((p["SP"], p.mot(p["SP"] + 2, "SS"), p.mot(p["SP"], "SS")))      # push bp : entrée dans fact
p.suivi = suivi; p.executer()
print("entrée dans fact    SP     paramètre   adresse de retour")
for k, (sp, n, r) in enumerate(vus): print(f"  appel n° {k + 1}       {sp:04X}       {n}          {r:04X}")
print(f"à la fin : 5! = {p['BX']}, SP = {p['SP']:04X} (la pile est revenue à sa place), {p.n} instructions")
