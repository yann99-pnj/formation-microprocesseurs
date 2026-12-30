; Le plus grand nombre d'un tableau : avec signe, puis sans signe. Deux sauts, deux reponses.
cpu 8086
org 100h
        mov  si, tableau
        mov  cx, N - 1
        mov  ax, [si]           ; AX : maximum signe
        mov  bx, ax             ; BX : maximum non signe
suite:  add  si, 2
        mov  dx, [si]
        cmp  dx, ax
        jle  pas_signe          ; Less or Equal : comparaison SIGNEE
        mov  ax, dx
pas_signe:
        cmp  dx, bx
        jbe  pas_brut           ; Below or Equal : comparaison NON signee
        mov  bx, dx
pas_brut:
        loop suite

        push bx
        call hexa
        pop  ax
        call hexa
        mov  ax, 4C00h
        int  21h

hexa:   mov  cx, 4              ; afficher AX en hexadecimal, quatre chiffres
.c:     push cx
        mov  cl, 4              ; le 8086 ne sait tourner que de 1, ou de CL
        rol  ax, cl             ; amener les 4 bits de gauche a droite
        pop  cx
        push ax
        and  al, 0Fh
        cmp  al, 10
        jb   .n
        add  al, 7              ; de '9' a 'A', il y a 7 caracteres d'ecart
.n:     add  al, '0'
        mov  dl, al
        mov  ah, 02h
        int  21h
        pop  ax
        loop .c
        mov  dl, ' '
        mov  ah, 02h
        int  21h
        ret

tableau dw 12, -5, 300, -1, 42
N       equ ($ - tableau) / 2
