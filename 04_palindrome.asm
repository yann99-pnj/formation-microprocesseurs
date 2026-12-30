; Lire une phrase au clavier et dire si c'est un palindrome, sans tenir compte des espaces.
cpu 8086
org 100h
        mov  dx, question
        mov  ah, 09h            ; afficher jusqu'au signe $
        int  21h
        mov  dx, tampon
        mov  ah, 0Ah            ; lire une ligne
        int  21h

        mov  si, tampon + 2     ; premier caractere
        mov  bl, [tampon + 1]   ; nombre de caracteres lus
        xor  bh, bh
        lea  di, [si + bx - 1]  ; dernier caractere
suite:  cmp  si, di
        jae  oui                ; les deux doigts se sont croises
        mov  al, [si]
        cmp  al, ' '
        jne  .g
        inc  si
        jmp  suite
.g:     mov  ah, [di]
        cmp  ah, ' '
        jne  .d
        dec  di
        jmp  suite
.d:     or   ax, 2020h          ; mettre les deux lettres en minuscules d'un coup
        cmp  al, ah
        jne  non
        inc  si
        dec  di
        jmp  suite

oui:    mov  dx, rep_oui
        jmp  fin
non:    mov  dx, rep_non
fin:    mov  ah, 09h
        int  21h
        mov  ax, 4C00h
        int  21h

question db "Phrase : $"
rep_oui  db "  -> palindrome$"
rep_non  db "  -> pas un palindrome$"
tampon   db 40, 0               ; taille maximale, puis taille lue
         times 41 db 0
