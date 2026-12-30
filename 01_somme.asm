; Additionner un tableau de six nombres.
cpu 8086
org 100h                        ; un fichier .COM commence toujours en 0100h

        mov  si, tableau        ; SI : adresse du premier nombre
        mov  cx, 6              ; CX : combien il en reste
        xor  ax, ax             ; AX = 0, plus court que mov ax, 0
suite:  add  ax, [si]           ; AX = AX + le mot pointe par SI
        add  si, 2              ; un mot fait DEUX octets
        loop suite              ; CX = CX - 1, et sauter s'il n'est pas nul

        call afficher
        mov  ax, 4C00h          ; rendre la main a DOS
        int  21h

; afficher AX en decimal : on divise par 10, les restes sortent a l'envers
afficher:
        mov  bx, 10
        xor  cx, cx
.div:   xor  dx, dx             ; DIV utilise DX:AX, il faut donc vider DX
        div  bx                 ; AX = quotient, DX = reste
        push dx                 ; la pile remet les chiffres a l'endroit
        inc  cx
        test ax, ax
        jnz  .div
.ecr:   pop  dx
        add  dl, '0'            ; le chiffre 7 devient le caractere '7'
        mov  ah, 02h
        int  21h
        loop .ecr
        ret

tableau dw 1200, 34, 560, 7, 89, 110
