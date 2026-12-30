; Repondre soi-meme a la division par zero (interruption 0).
cpu 8086
org 100h
        mov  dx, reponse
        mov  ax, 2500h          ; DOS : placer DS:DX dans le vecteur 0
        int  21h

        mov  ax, 1000
        mov  bl, 0
        div  bl                 ; aie
        mov  dx, message
        mov  ah, 09h
        int  21h
        mov  ax, 4C00h
        int  21h

reponse:
        push bp                 ; une interruption ne doit RIEN abimer
        mov  bp, sp
        add  word [bp + 2], 2   ; sauter le DIV fautif (2 octets) : utile depuis le 80286,
                                ; a retirer sur un vrai 8086, qui empile deja l'adresse suivante
        pop  bp
        xor  ax, ax             ; decision : le resultat vaudra 0
        iret                    ; rend IP, CS et les drapeaux

message db "Division par zero rattrapee, le programme continue.$"
