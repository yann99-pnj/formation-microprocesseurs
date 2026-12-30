"""Assemble un programme 8086 (NASM) et l'exécute sur un processeur émulé. Usage : python lancer86.py prog.asm [texte tapé au clavier]
Il remplace le strict nécessaire de DOS : INT 21h, fonctions 01h, 02h, 09h, 0Ah, 25h et 4Ch."""
import subprocess, sys, tempfile, os
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INTR, UC_HOOK_CODE, UC_HOOK_INSN, UcError
from unicorn.x86_const import *
R = dict(AX=UC_X86_REG_AX, BX=UC_X86_REG_BX, CX=UC_X86_REG_CX, DX=UC_X86_REG_DX, SI=UC_X86_REG_SI, DI=UC_X86_REG_DI, BP=UC_X86_REG_BP, SP=UC_X86_REG_SP,
         IP=UC_X86_REG_IP, CS=UC_X86_REG_CS, DS=UC_X86_REG_DS, SS=UC_X86_REG_SS, ES=UC_X86_REG_ES, F=UC_X86_REG_EFLAGS)
SEG = 0x0700                                             # segment où DOS aurait chargé le programme

class PC:
    def __init__(self, source, clavier="", sortie=None, entree=None):
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "p.com"); subprocess.run(["nasm", "-f", "bin", "-w-all", "-o", b, source], check=True); self.code = open(b, "rb").read()
        self.uc = u = Uc(UC_ARCH_X86, UC_MODE_16); u.mem_map(0, 1 << 20); u.mem_write(SEG * 16 + 0x100, self.code)
        for r in ("CS", "DS", "ES", "SS"): u.reg_write(R[r], SEG)
        u.reg_write(R["SP"], 0xFFFE); self.clavier, self.ecran, self.n, self.suivi, self.a_chaque = list(clavier), "", 0, None, None
        u.hook_add(UC_HOOK_INTR, self.interruption); u.hook_add(UC_HOOK_CODE, self.pas)
        if sortie: u.hook_add(UC_HOOK_INSN, lambda uc, port, t, v, _: sortie(port, v), None, 1, 0, UC_X86_INS_OUT)
        if entree: u.hook_add(UC_HOOK_INSN, lambda uc, port, t, _: entree(port), None, 1, 0, UC_X86_INS_IN)
    def __getitem__(self, r): return self.uc.reg_read(R[r])
    def __setitem__(self, r, v): self.uc.reg_write(R[r], v & 0xFFFF)
    def lire(self, a, n=1, seg="DS"): return self.uc.mem_read((self[seg] * 16 + a) & 0xFFFFF, n)
    def mot(self, a, seg="DS"): return int.from_bytes(self.lire(a, 2, seg), "little")
    def empiler(self, v): self["SP"] = self["SP"] - 2; self.uc.mem_write(self["SS"] * 16 + self["SP"], int(v & 0xFFFF).to_bytes(2, "little"))
    def touche(self): return self.clavier.pop(0) if self.clavier else "\r"

    def pas(self, uc, adresse, taille, _):
        self.n += 1
        if self.suivi: self.suivi(self, adresse - self["CS"] * 16, taille)
        if self.a_chaque: self.a_chaque(self)
    def saut_interruption(self, n):                      # ce que fait vraiment le processeur
        v = self.uc.mem_read(4 * n, 4); self.empiler(self["F"]); self.empiler(self["CS"]); self.empiler(self["IP"])
        self["F"] = self["F"] & ~0x300; self["CS"] = int.from_bytes(v[2:], "little"); self["IP"] = int.from_bytes(v[:2], "little")
    def interruption(self, uc, n, _):
        if n != 0x21 or any(uc.mem_read(4 * n, 4)): return self.saut_interruption(n) if any(uc.mem_read(4 * n, 4)) else self.erreur(n)
        ah, al, dx = self["AX"] >> 8, self["AX"] & 255, self["DX"]
        if ah == 0x01: c = self.touche(); self.ecran += c; self["AX"] = (ah << 8) | ord(c)
        elif ah == 0x02: self.ecran += chr(dx & 255)
        elif ah == 0x09:
            while (c := self.lire(dx)[0]) != 36: self.ecran += chr(c); dx += 1
        elif ah == 0x0A:
            m = self.lire(dx)[0]; t = ""
            while (c := self.touche()) != "\r": t += c
            t = t[:m - 1]; self.ecran += t; uc.mem_write(self["DS"] * 16 + dx + 1, bytes([len(t)]) + t.encode() + b"\r")
        elif ah == 0x25: uc.mem_write(4 * al, dx.to_bytes(2, "little") + self["DS"].to_bytes(2, "little"))
        elif ah == 0x4C: uc.emu_stop()
        else: raise SystemExit(f"fonction DOS {ah:02X}h non prévue")
    def erreur(self, n): self.ecran += f"\n[interruption {n} sans programme pour y répondre]"; self.uc.emu_stop()
    def executer(self, maxi=2_000_000): self.uc.emu_start(SEG * 16 + 0x100, 0, count=maxi); return self

if __name__ == "__main__":
    suite = [a.replace("\\r", "\r") for a in sys.argv[2:]] or [""]
    for t in suite:
        p = PC(sys.argv[1], t).executer(); print(p.ecran.replace("\r", "")); print(f"[{len(p.code)} octets, {p.n} instructions exécutées]")
