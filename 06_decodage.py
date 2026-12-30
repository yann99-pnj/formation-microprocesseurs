"""Décodage d'adresses : quel circuit répond à quelle adresse ? On déduit la carte mémoire des équations, et on cherche les conflits."""
bit = lambda a, n: a >> n & 1
def carte(circuits, bits=20, pas=1024):
    zones, avant, debut = [], None, 0
    for a in range(0, (1 << bits) + 1, pas):
        q = tuple(n for n, f in circuits.items() if f(a)) if a < 1 << bits else "fin"
        if q != avant:
            if avant: zones.append((debut, a - 1, avant))
            avant, debut = q, a
    for d, f, q in zones: print(f"  {d:05X}h à {f:05X}h  {(f - d + 1) // 1024:4d} Ko  {' + '.join(q)}{'   CONFLIT : deux circuits parlent ensemble !' if len(q) > 1 else ''}")
print("décodage complet : RAM 128 Ko, ROM 64 Ko en haut")
carte({"RAM": lambda a: not bit(a, 19) and not bit(a, 18) and not bit(a, 17), "ROM": lambda a: a >> 16 == 0xF})
print("décodage partiel : on économise des portes, la RAM apparaît plusieurs fois")
carte({"RAM (image)": lambda a: not bit(a, 19) and not bit(a, 18), "ROM": lambda a: a >> 16 == 0xF})
print("une faute : l'étudiant a oublié A16 pour la ROM, et placé une RAM vidéo en E0000h")
carte({"vidéo": lambda a: a >> 15 == 0xE0000 >> 15, "ROM": lambda a: a >> 17 == 0x7})
