"""Un pipeline classique à 5 étages : LI lecture, DI décodage, EX calcul, ME mémoire, ER écriture."""
def derouler(prog, avance=True, afficher=True):
    """prog : (texte, registre écrit, registres lus, genre). Rend le nombre de cycles."""
    pret = {}; di_libre = 2; lignes = []
    for k, (t, ecrit, lus, genre) in enumerate(prog):
        di = max(di_libre, 2 + k)
        di = max([di] + [pret.get(r, 0) for r in lus])                                                          # attendre les données
        lignes.append((t, di)); di_libre = di + (3 if genre == "saut pris" else 1)                               # saut pris : 2 instructions jetées
        if ecrit: pret[ecrit] = (di + (2 if genre == "lecture" else 1)) if avance else di + 3
    fin = lignes[-1][1] + 3
    if afficher:
        print("  " + " " * 18 + "".join(f"{c:<3d}" for c in range(1, fin + 1)))
        for i, (t, di) in enumerate(lignes):
            d = (lignes[i - 1][1] if i else 1); print(f"  {t:18s}" + "   " * (d - 1) + "LI " + "·· " * (di - d - 1) + "DI EX ME ER")
    return fin
P = [("lw  r1, 0(r9)", "r1", ["r9"], "lecture"), ("add r2, r1, r3", "r2", ["r1", "r3"], ""), ("sub r4, r2, r5", "r4", ["r2", "r5"], ""), ("sw  r4, 4(r9)", None, ["r4", "r9"], ""), ("add r6, r7, r8", "r6", ["r7", "r8"], "")]
print("sans raccourci entre étages"); a = derouler(P, False); print("avec raccourcis (forwarding)"); b = derouler(P)
Q = [P[0], P[4], P[1], P[2], P[3]]; print("avec raccourcis, et une instruction déplacée par le compilateur"); c = derouler(Q)
print(f"cycles : {a}, {b}, {c}")
print("\ncoût des sauts : un saut toutes les 5 instructions, 15 instructions jetées à chaque erreur (processeur moderne)")
for p in (.5, .9, .99): print(f"  prédiction juste à {100 * p:.0f} % : {1 + (1 - p) * 15 / 5:.2f} cycle par instruction")
