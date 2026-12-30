; Factorielle recursive : chaque appel garde son nombre sur la pile.
cpu 8086
org 100h
        mov  ax, 5
        push ax                 ; le parametre passe par la pile
        call fact               ; resultat dans AX
        mov  bx, ax
        mov  ax, 4C00h
        int  21h

fact:   push bp                 ; sauver BP de l'appelant
        mov  bp, sp             ; BP : point fixe pour retrouver le parametre
        mov  ax, [bp + 4]       ; +0 : ancien BP, +2 : adresse de retour, +4 : parametre
        cmp  ax, 1
        jbe  .un
        dec  ax
        push ax
        call fact               ; AX = (n-1)!
        mul  word [bp + 4]      ; AX = AX * n
        jmp  .fin
.un:    mov  ax, 1
.fin:   pop  bp
        ret  2                  ; revenir ET retirer le parametre
