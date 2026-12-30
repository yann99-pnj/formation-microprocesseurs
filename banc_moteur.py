"""La machine simulée autour du projet 3 : moteur, fin de course, minuteur et contrôleur d'interruptions."""
from lancer86 import PC
class Machine:
    PHASES = [0b0011, 0b0110, 0b1100, 0b1001]
    def __init__(s): s.pos, s.phase, s.sauts, s.journal, s.ms, s.attente, s.fin, s.dernier, s.vus = 37, None, 0, [], 0, 0, True, 0, []
    def sortie(s, port, v):
        if port == 0x20: s.fin = True
        if port == 0x60 and v in s.PHASES:
            k = s.PHASES.index(v)
            if s.phase is not None:
                d = (k - s.phase + 1) % 4 - 1
                if d == 2: s.sauts += 1                  # deux phases d'écart : le vrai moteur décrocherait
                else: s.pos += d
                s.vus.append(s.ms - s.dernier)
            s.phase, s.dernier = k, s.ms; s.journal.append((s.ms, s.pos))
    def entree(s, port): return int(s.pos <= 0) if port == 0x61 else 0
    def tic(s, pc):
        if pc.n % 400 == 0: s.ms += 1; s.attente += 1    # 400 instructions par milliseconde
        if s.attente and s.fin and pc["F"] & 0x200: s.attente -= 1; s.fin = False; pc.saut_interruption(8)
m = Machine(); p = PC("projet3_moteur.asm", sortie=m.sortie, entree=m.entree); p.a_chaque = m.tic; p.executer(5_000_000)
ext = [m.journal[0]] + [b for a, b, c in zip(m.journal, m.journal[1:], m.journal[2:]) if (b[1] - a[1]) * (c[1] - b[1]) < 0] + [m.journal[-1]]
print("le moteur est parti de la position 37, inconnue du programme")
print("positions où il a changé de sens :", ", ".join(f"{x} (à {t} ms)" for t, x in ext[1:]))
print(f"pas perdus : {m.sauts} ; intervalle entre deux pas : de {min(m.vus[1:])} à {max(m.vus[1:])} ms ; durée {m.ms} ms, {p.n} instructions")
