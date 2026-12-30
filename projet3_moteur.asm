; Moteur pas a pas sur un circuit 8255 : port A = bobines, port B = fin de course (bit 0).
; Le minuteur interrompt le processeur 1000 fois par seconde (INT 08h). Un pas toutes les PERIODE interruptions.
cpu 8086
PA      equ 60h
PB      equ 61h
CMD     equ 63h
org 100h
        mov  al, 10000010b      ; mode 0 : A en sortie, B en entree
        out  CMD, al
        mov  dx, tic
        mov  ax, 2508h
        int  21h                ; installer notre programme dans le vecteur 8
        sti

        mov  byte [sens], -1    ; 1. chercher l'origine
        mov  word [reste], 9999
orig:   in   al, PB
        test al, 1
        jz   orig
        cli                     ; toucher a deux variables liees : pas d'interruption au milieu
        mov  word [reste], 0
        mov  word [position], 0
        sti

        mov  si, trajet         ; 2. suivre la liste des positions
encore: lodsw                   ; AX = mot suivant, SI avance tout seul
        cmp  ax, 8000h
        je   fini
        sub  ax, [position]
        mov  bl, 1
        jns  .s
        neg  ax
        mov  bl, -1
.s:     cli
        mov  [sens], bl
        mov  [reste], ax
        sti
.att:   cmp  word [reste], 0
        jne  .att
        jmp  encore
fini:   cli
        mov  ax, 4C00h
        int  21h

tic:    push ax                 ; ---- interruption du minuteur ----
        push bx
        push ds
        push cs
        pop  ds                 ; DS pouvait valoir n'importe quoi
        cmp  word [reste], 0
        je   .fin
        dec  byte [compte]
        jnz  .fin
        mov  byte [compte], PERIODE
        dec  word [reste]
        mov  al, [sens]
        cbw                     ; etendre le signe : -1 reste -1 sur 16 bits
        add  [position], ax
        mov  bx, [phase]        ; PAS la position : elle est remise a zero en route, la phase jamais
        add  bx, ax
        and  bx, 3              ; quatre phases
        mov  [phase], bx
        mov  al, [phases + bx]
        out  PA, al
.fin:   mov  al, 20h
        out  20h, al            ; fin d'interruption, pour le controleur 8259
        pop  ds
        pop  bx
        pop  ax
        iret

PERIODE  equ 3
phases   db 0011b, 0110b, 1100b, 1001b      ; deux bobines a la fois : plus de couple
trajet   dw 200, 50, 120, 0, 8000h
position dw 0
reste    dw 0
phase    dw 0
sens     db 1
compte   db PERIODE
