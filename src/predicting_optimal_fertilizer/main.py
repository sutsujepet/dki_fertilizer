"""Stellt den interaktiven Einstiegspunkt für das Fertilizer-Projekt bereit.

Dieses Modul stellt ein textbasiertes Hauptmenü zur Verfügung, über das:

- Trainingsdaten aus der SQL-Datenbank geladen werden,
- eine Visualisierung der Daten erstellt werden kann,
- Machine-Learning-Modelle trainiert werden können.

Die Auswahl der Menüoptionen und wichtige Verarbeitungsschritte werden über
den Modul-Logger protokolliert.
"""

import logging

import pandas as pd

import predicting_optimal_fertilizer.config.model_config as config
import predicting_optimal_fertilizer.data as data
import predicting_optimal_fertilizer.models as models
from predicting_optimal_fertilizer.config.logging_config import setup_logging


logger = logging.getLogger(__name__)


def main() -> None:
    """Startet das interaktive Hauptmenü des Fertilizer-Projekts.

    Über das Hauptmenü können Daten aus der SQL-Datenbank geladen,
    Visualisierungen erstellt und Modelle trainiert werden.

    Returns:
        None: Die Funktion läuft, bis das Programm extern beendet wird.
    """
    # Setup logging
    setup_logging()

    # Main menu loop
    df: pd.DataFrame

    while True:
        print("─────── DKI Fertilizer ───────\n")
        print("=== Main Menu ===")
        print("[d] load data from sql database")
        print("[v] visualize data")
        print("[t] train models")

        choice = input("Select an option: ")

        match choice:
            case "d":
                logger.debug(
                    "Option '[d] load data from sql databases' selected."
                )

                print("encoding options:")
                print("[1] Label")
                print("[2] One Hot")

                e = int(input("choose encoding: "))

                match e:
                    case 1:
                        logger.debug(
                            "Encoding option '[1] Label' selected."
                        )
                    case 2:
                        logger.debug(
                            "Encoding option '[2] One Hot' selected."
                        )

                df = data.load(data.Encoding(e))

            case "v":
                logger.debug("Option '[v] visualize data' selected.")

                # df = data.load(data.Encoding.label)
                data.visualize(df, 1000)

            case "t":
                logger.debug("Option '[t] train models' selected.")

                sample = df.sample(n=1000, random_state=42)
                models.train(sample, config.ModelConfig)

            case _:
                logger.warning("Invalid option: '%s'", choice)


if __name__ == "__main__":
    main()
