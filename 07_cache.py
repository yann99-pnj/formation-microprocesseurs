"""Un cache simulé : même calcul, même nombre d'accès, mais pas le même ordre."""
class Cache:
    def __init__(s, taille, ligne, voies): s.l, s.v, s.n = ligne, voies, taille // ligne // voies; s.e = [[] for _ in range(s.n)]; s.rate = s.total = 0
    def lire(s, a):
        b = a // s.l; e = s.e[b % s.n]; s.total += 1
        if b in e: e.remove(b)
        else:
            s.rate += 1
            if len(e) == s.v: e.pop(0)                   # la plus anciennement utilisée s'en va (LRU)
        e.append(b)
N = 256                                                  # matrice de 256 x 256 entiers de 4 octets : 256 Ko
def essai(nom, adresses, **k):
    c = Cache(**({"taille": 32768, "ligne": 64, "voies": 8} | k)); [c.lire(a) for a in adresses]; r = c.rate / c.total; print(f"{nom:44s} {100 * r:5.1f} % d'échecs, temps moyen {4 + r * 200:5.1f} cycles")
essai("ligne par ligne", (4 * (i * N + j) for i in range(N) for j in range(N)))
essai("colonne par colonne", (4 * (i * N + j) for j in range(N) for i in range(N)))
essai("colonne par colonne, par blocs de 16 lignes", (4 * (i * N + j) for b in range(0, N, 16) for j in range(N) for i in range(b, b + 16)))
print("deux tableaux de 4 Ko, lus en alternance, placés à 32 Ko d'écart :")
pair = [a for _ in range(4) for k in range(0, 4096, 4) for a in (k, k + 32768)]
essai("  cache à correspondance directe", pair, voies=1); essai("  cache à 2 voies", pair, voies=2)
