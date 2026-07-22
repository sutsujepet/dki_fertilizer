# Docs used for this Project

## HPC Cluster
    übersicht:             https://docs.hpc.hs-osnabrueck.de/de/
    verbinden mit vscode:  https://docs.hpc.hs-osnabrueck.de/de/pages/usage/auth/vs-code.html
    verbinden mit ssh in console:
    
        Es folgt das benötigte Vorgehen zum anlegen der ssh config unter Windows:
            - powershell in C:\Users\<USER>\.ssh öffnen
            - Ordner hiper4all anlegen:

                mkdir -p ~/.ssh/hiper4all

            - Public/Private keypair generieren:

                ssh-keygen -t ed25519 -C <USER> -f hiper4all/id_ed25519

            - Public key an login node des hpc clusters senden
              ! wichtig Benutzerkürzel statt <USER> angeben!

                type hiper4all\id_ed25519.pub | ssh <USER>@hpc.hs-osnabrueck.de "cat >> .ssh/authorized_keys"

                Der Obige befehl ist das windows äquivalent zu ssh-copy-id! Die Dokumentation ist an dieser stelle Falsch.

            - nun kann mir ssh hpc.hs-osnabrueck.de die authentifizierung getestet werden.
              shh sollte automatisch den Konfigurierten benutzer anmelden.
                