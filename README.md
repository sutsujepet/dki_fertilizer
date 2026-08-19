# Predicting Optimal Fertilizer

Im Rahmen der Lehrveranstaltung „Datengetriebene KI-Entwicklung“ bearbeitet unser Team den
Kaggle-Wettbewerb „Playground Series Season 5, Episode 6 – Predicting Optimal Fertilizers“.1

Ziel dabei ist es, maschinell zu erlernen, welches Düngemittel für eine bestimmte Feldsituation
optimal geeignet ist.

Das Projekt umfasst zwei grundlegende Teilaspekte:

1. Identifikation und Umsetzung einer geeigneten Datenhaltung / eines geeigneten
   Datenmanagements für die Daten
2. Durchführung eines KI-Projektes

---

## Voraussetzungen

- **Python:** Version 3.12 oder höher
  [(zum Download)](https://www.python.org/downloads/)

---

## Installation

### 1. Virtuelle Umgebung erstellen

*Optional, aber empfohlen.*

Im Projektverzeichnis muss folgender Befehl ausgeführt werden:

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate.bat

# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# zum deaktivieren unter allen Betriebssystemen
deactivate
```

### 2. Abhängigkeiten installieren

```bash
pip install -e .
```

---

## Verwendung

### Tool starten

```bash
python -m predicting_optimal_fertilizer.main
```

---

## HPC Cluster

### Übersicht

https://docs.hpc.hs-osnabrueck.de/de/

### Verbinden mit VS Code

https://docs.hpc.hs-osnabrueck.de/de/pages/usage/auth/vs-code.html

### Virtuelles Python Environment starten

#### Allgemein

```bash
source my-venv/bin/activate
```

#### Von Tapken

```bash
source /cluster/groups/l_iui_hetapken_dki_ss26/venvs/tensorflow/venv/bin/activate
```

- beinhaltet nicht alle packete die wir brauchen. (`sqlalchemy`, `psycopg2`)

#### Eigenes Python Environment aufsetzten!

- https://docs.hpc.hs-osnabrueck.de/en/pages/usage/web/apps/python/create-env.html

- danach zum starten von überall:

  ```bash
  source /cluster/user/$USER/venvs/my-venv/bin/activate
  ```

- aktuelles verzeichnis wiedergeben:

  ```bash
  pwd
  ```

- `requirements.txt` generieren:

  ```bash
  pip install pipreqs
  pipreqs pfad/zu/projekt
  ```

- alle requirements installieren:

  ```bash
  pip install -r requirements
  ```

- psycopg2 manuell installieren um build from source zu vermeiden:

  ```bash
  pip install psycopg2-binary
  ```

### Slurm Job zum Ausführen

```bash
srun \
    --account=l_iui_hetapken_dki_ss26 \
    --ntasks=1 \
    --cpus-per-task=2 \
    --time=HH:MM:SS \
    --gres=gpu:1g.5gb:1 \
    python3 <my_script>.py

# Beispiel

srun \
    --account=l_iui_hetapken_dki_ss26 \
    --ntasks=1 \
    --cpus-per-task=2 \
    --time=08:00:00 \
    --gres=gpu:1g.5gb:1 \
    python3 -m predicting_optimal_fertilizer.main
```

### Verbinden mit SSH in der Console

Es folgt das benötigte Vorgehen zum anlegen der SSH Config unter Windows:

- Powershell in `C:\Users\<USER>\.ssh` öffnen

- Ordner `hiper4all` anlegen:

  ```bash
  mkdir -p ~/.ssh/hiper4all
  ```

- Public/Private Keypair generieren:

  ```bash
  ssh-keygen -t ed25519 -C <USER> -f hiper4all/id_ed25519
  ```

- Public Key an Login Node des HPC Clusters senden

  > **Wichtig:** Benutzerkürzel statt `<USER>` angeben!

  ```bash
  type hiper4all\id_ed25519.pub | ssh <USER>@hpc.hs-osnabrueck.de "cat >> .ssh/authorized_keys"
  ```

  Der obige Befehl ist das Windows Äquivalent zu `ssh-copy-id`! Die Dokumentation ist an dieser Stelle falsch.

- Nun kann mit `ssh hpc.hs-osnabrueck.de` die Authentifizierung getestet werden.

  SSH sollte automatisch den konfigurierten Benutzer anmelden.

---

## DVC

### DVC-Remote konfigurieren

Jedes Teammitglied ersetzt `<BENUTZERNAME>` durch den eigenen NetCase-Benutzernamen:

```bash
dvc remote add -d netcase "webdavs://netcase.hs-osnabrueck.de/remote.php/dav/files/<BENUTZERNAME>/dki_remote"
```

Benutzernamen konfigurieren:

```bash
dvc remote modify netcase user "<BENUTZERNAME>"
```

Passwort bei Bedarf abfragen:

```bash
dvc remote modify --local netcase ask_password true
```

Alternativ kann das Passwort lokal gespeichert werden:

```bash
dvc remote modify --local netcase password "<PASSWORT>"
```

Die Datei `.dvc/config.local` wird **nicht** in Git versioniert und enthält nur benutzerspezifische Zugangsdaten.

### Daten und Modelle herunterladen

Nach dem Klonen des Repositorys:

```bash
dvc pull
```

Dadurch werden alle mit DVC versionierten Dateien (z. B. Trainingsdaten und Modelle) aus dem gemeinsamen NetCase-Ordner heruntergeladen.

### Änderungen hochladen

Nach dem Training und nachdem neue Modelle oder andere DVC-Dateien mit `dvc add` aktualisiert wurden:

```bash
dvc add artifacts/models
dvc push
```

Dadurch werden die neuen DVC-Dateien in den gemeinsamen NetCase-Ordner hochgeladen.

> **Hinweis:** Änderungen an den `.dvc`-Dateien sowie an Konfigurations- oder Parameterdateien müssen zusätzlich wie gewohnt mit Git committed und gepusht werden.

###  Bei Änderungen der Daten in SQL

Snapshot der Daten liegt auf netcase: training_data.parquet

Git speichert nur die zugehörige dvc-Datei: training_data.parquet.dvc

Bei folgenden Änderungen der Daten muss __export_training_data.py__ erneut ausgeführt werden:

- Daten in PostgreSQL
- Labels
- Spalten oder Features
- SQL-Abfragen
- Encoding
- Filterung der Trainingsdaten

Danach:

```bash
dvc add data/raw/training_data.parquet
dvc push
git add data/raw/training_data.parquet.dvc
git commit -m "Update training dataset"
git push
```
Dadurch wird in Netcase der neue Snapshot abgelegt.

Späterer Zugriff auf die "alten" Daten:

```bash
git checkout <alter_commit>
dvc pull
```

## Autoren

- Justus Tepe
- Erik Schlichtermann
- Jan Vorndieke