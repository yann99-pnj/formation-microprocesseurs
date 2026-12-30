"""Construire un processeur : jeu d'instructions, assembleur, et exécution étape par étape."""
import re
# Une instruction = 16 bits : 4 bits de code, puis 3 registres de 3 bits, ou un registre et 9 bits de constante signée.
OPS = "ADD SUB AND OR SHL SHR LDI LD ST BEQ BLT JAL JR ADDI MUL HLT".split(); R3 = {"ADD", "SUB", "AND", "OR", "SHL", "SHR", "MUL"}

def assembler(texte):
    lignes, etiq = [], {}
    for l in texte.splitlines():
        l = l.split(";")[0].strip()
        while m := re.match(r"(\w+):\s*", l): etiq[m[1]] = len(lignes); l = l[m.end():]
        if l: lignes.append(l)
    mots = []
    for pc, l in enumerate(lignes):
        op, *a = l.replace(",", " ").split(); c = OPS.index(op) << 12; r = lambda k: int(a[k][1]); n = lambda k: etiq[a[k]] if a[k] in etiq else int(a[k])
        if op in R3: c |= r(0) << 9 | r(1) << 6 | r(2) << 3
        elif op == "LDI": c |= r(0) << 9 | n(1) & 511
        elif op in ("LD", "ST", "ADDI"): c |= r(0) << 9 | r(1) << 6 | (n(2) if len(a) > 2 else 0) & 63
        elif op in ("BEQ", "BLT"): d = etiq[a[2]] - pc - 1; assert -32 <= d < 32, "saut trop long"; c |= r(0) << 9 | r(1) << 6 | d & 63
        elif op == "JAL": c |= r(0) << 9 | (etiq[a[1]] - pc - 1) & 511
        elif op == "JR": c |= r(0) << 9
        mots.append(c)
    return mots, lignes

signe = lambda v, b: v - (1 << b) if v >> (b - 1) & 1 else v
class Processeur:
    def __init__(s, prog, mem=()): s.prog, s.r, s.pc, s.mem, s.n, s.cycles = prog, [0] * 8, 0, list(mem) + [0] * 256, 0, 0
    def etape(s):
        mot = s.prog[s.pc]; s.pc += 1                                                 # 1. LIRE
        op, a, b, c = OPS[mot >> 12], mot >> 9 & 7, mot >> 6 & 7, mot >> 3 & 7        # 2. DÉCODER : de simples fils
        x, y, i6, i9 = s.r[b], s.r[c], signe(mot & 63, 6), signe(mot & 511, 9); res = None
        if op in R3: res = {"ADD": x + y, "SUB": x - y, "AND": x & y, "OR": x | y, "SHL": x << (y & 15), "SHR": (x & 0xFFFF) >> (y & 15), "MUL": x * y}[op]      # 3. CALCULER
        elif op == "LDI": res = i9
        elif op == "ADDI": res = x + i6
        elif op == "LD": res = s.mem[x + i6]                                          # 4. MÉMOIRE
        elif op == "ST": s.mem[x + i6] = s.r[a]
        elif op == "BEQ": s.pc += i6 * (s.r[a] == x)
        elif op == "BLT": s.pc += i6 * (s.r[a] < x)
        elif op == "JAL": res = s.pc; s.pc += i9
        elif op == "JR": s.pc = s.r[a]
        if res is not None and a: s.r[a] = signe(res & 0xFFFF, 16)                    # 5. ÉCRIRE ; r0 vaut toujours 0
        s.n += 1; s.cycles += {"LD": 5, "ST": 4, "BEQ": 3, "BLT": 3, "JR": 3}.get(op, 4); return op != "HLT"
    def executer(s, maxi=100000):
        while s.n < maxi and s.etape(): pass
        return s

TRI = """
        LDI r1, 0          ; i = 0
        LDI r7, 8          ; nombre d'elements
ext:    ADDI r2, r1, 1     ; j = i + 1
        BLT r2, r7, int
        HLT
int:    LD  r3, r1, 0
        LD  r4, r2, 0
        BLT r3, r4, bon    ; deja dans l'ordre
        ST  r4, r1, 0      ; sinon, echanger
        ST  r3, r2, 0
bon:    ADDI r2, r2, 1
        BLT r2, r7, int
        ADDI r1, r1, 1
        BEQ r0, r0, ext    ; toujours vrai : saut inconditionnel
"""
PGCD = """
        JAL r6, pgcd       ; appel : r6 garde l'adresse de retour
        ST  r1, r0, 2
        HLT
pgcd:   LD  r1, r0, 0
        LD  r2, r0, 1
b:      BEQ r1, r2, fin
        BLT r1, r2, inf
        SUB r1, r1, r2
        BEQ r0, r0, b
inf:    SUB r2, r2, r1
        BEQ r0, r0, b
fin:    JR  r6
"""
if __name__ == "__main__":
    mots, lignes = assembler(TRI)
    print("les cinq premières instructions, en binaire"); [print(f"  {k:2d}  {m:016b}  {m:04X}   {l}") for k, (m, l) in enumerate(zip(mots[:5], lignes))]
    p = Processeur(mots, [42, -7, 300, 0, 15, -120, 8, 99]).executer(); print(f"trié : {p.mem[:8]}  ({p.n} instructions, {p.cycles} cycles, {p.cycles / p.n:.1f} cycles par instruction)")
    p = Processeur(assembler(PGCD)[0], [1071, 462]).executer(); print(f"pgcd(1071, 462) = {p.mem[2]}  ({p.n} instructions)")
    import random; random.seed(1); ok = 0
    for _ in range(300): v = [random.randrange(-3000, 3000) for _ in range(8)]; ok += Processeur(mots, v).executer().mem[:8] == sorted(v)
    print(f"300 tableaux au hasard : {ok} bien triés")
