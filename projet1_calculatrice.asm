; Calculatrice : + - * / et parentheses, avec les priorites, sur des entiers signes de 16 bits.
; Methode : expression = termes separes par + -, terme = facteurs separes par * /, facteur = nombre ou (expression)
cpu 8086
org 100h
        mov  dx, tampon
        mov  ah, 0Ah
        int  21h
        mov  si, tampon + 2     ; SI : le caractere en cours, partage par tous
        call expression
        cmp  byte [si], 13      ; tout lu ?
        jne  erreur
        push ax
        mov  dl, ' '
        call caractere
        mov  dl, '='
        call caractere
        mov  dl, ' '
        call caractere
        pop  ax
        call afficher
quitter:
        mov  ax, 4C00h
        int  21h
erreur: mov  dx, faute
        mov  ah, 09h
        int  21h
        jmp  quitter

expression:                     ; resultat dans AX
        call terme
.b:     mov  bl, [si]
        cmp  bl, '+'
        je   .plus
        cmp  bl, '-'
        jne  .fin
        inc  si
        push ax                 ; garder le resultat partiel pendant l'appel
        call terme
        pop  bx
        sub  bx, ax
        mov  ax, bx
        jmp  .v
.plus:  inc  si
        push ax
        call terme
        pop  bx
        add  ax, bx
.v:     jo   deborde            ; drapeau O : resultat signe impossible
        jmp  .b
.fin:   ret

terme:  call facteur
.b:     mov  bl, [si]
        cmp  bl, '*'
        je   .fois
        cmp  bl, '/'
        jne  .fin
        inc  si
        push ax
        call facteur
        mov  bx, ax
        pop  ax
        test bx, bx
        jz   deborde
        cwd                     ; etendre le signe de AX dans DX
        idiv bx
        jmp  .b
.fois:  inc  si
        push ax
        call facteur
        pop  bx
        imul bx                 ; DX:AX = AX * BX ; O vaut 1 si cela depasse 16 bits
        jo   deborde
        jmp  .b
.fin:   ret

facteur:
        mov  bl, [si]
        cmp  bl, '-'
        je   .moins
        cmp  bl, '('
        je   .par
        cmp  bl, '0'
        jb   deborde
        cmp  bl, '9'
        ja   deborde
        xor  ax, ax
.n:     mov  bl, [si]
        sub  bl, '0'
        cmp  bl, 9
        ja   .fin               ; pas un chiffre : le nombre est fini
        inc  si
        mov  cx, 10
        mul  cx
        jo   deborde
        xor  bh, bh
        add  ax, bx
        js   deborde
        jmp  .n
.moins: inc  si
        call facteur
        neg  ax
.fin:   ret
.par:   inc  si
        call expression         ; recursif : la pile garde tout
        cmp  byte [si], ')'
        jne  deborde
        inc  si
        ret
deborde:
        jmp  erreur             ; on quitte le programme, la pile n'a plus d'importance

afficher:
        test ax, ax
        jns  .pos
        push ax
        mov  dl, '-'
        call caractere
        pop  ax
        neg  ax
.pos:   mov  bx, 10
        xor  cx, cx
.div:   xor  dx, dx
        div  bx
        push dx
        inc  cx
        test ax, ax
        jnz  .div
.ecr:   pop  dx
        add  dl, '0'
        call caractere
        loop .ecr
        ret
caractere:
        mov  ah, 02h
        int  21h
        ret

faute   db "  erreur$"
tampon  db 60, 0
        times 61 db 0
