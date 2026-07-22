# Docs used for this Project

## HPC Cluster
    übersicht:             https://docs.hpc.hs-osnabrueck.de/de/
    verbinden mit vscode:  https://docs.hpc.hs-osnabrueck.de/de/pages/usage/auth/vs-code.html

    virtuelles python envoronment starten:
        Allgemein: source my-venv/bin/activate
        von Tapken: source /cluster/groups/l_iui_hetapken_dki_ss26/venvs/tensorflow/venv/bin/activate
            - beinhaltet nicht alle packete die wir brauchen. (sqlalchemy, psycopg2)
        -> eigenes Python enviroment aufsetzten!
            - https://docs.hpc.hs-osnabrueck.de/en/pages/usage/web/apps/python/create-env.html
            - dannach zum starten von überall:
                source /cluster/user/$USER/venvs/my-venv/bin/activate
            - aktuelles verzeichnis wiedergeben: pwd
            - requirements.txt generieren:  pip install pipreqs
                                            pipreqs pfad/zu/projekt
            - alle requirements installieren: pip install -r requirements
            - psycopg2 manuell installieren um build from source zu vermeiden: pip install psycopg2-binary

    slurm job zum ausführen:
        srun \
        --account=l_iui_hetapken_dki_ss26 \
        --ntasks=1 \
        --cpus-per-task=2 \
        --time=HH:MM:SS \
        --gres=gpu:1g.5gb:1 \
        python3 <my_script>.py
    
    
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
                