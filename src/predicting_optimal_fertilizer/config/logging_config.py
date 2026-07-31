"""Konfiguration des zentralen Loggings für das Projekt.

Dieses Modul stellt eine zentrale Funktion zur Konfiguration des Loggings bereit.
Logmeldungen werden sowohl in der Konsole als auch in einer zeitgestempelten
Logdatei im Verzeichnis ``logs`` ausgegeben.

Die Logdateien werden mit folgendem Format erstellt:

    YYYY-MM-DD_HH-MM-SS.log
"""
import logging
import logging.config
from datetime import datetime
from pathlib import Path

def setup_logging(log_level: str = "INFO") -> None:
    '''Konfiguriert das Logging.

    Args:
        log_level (str): Gibt an, ab welchem Log-Level Meldungen verarbeitet und ausgegeben werden.
            Mögliche Werte sind DEBUG, INFO, WARNING, ERROR und CRITICAL.
            Standardwert: INFO
    '''
    log_directory = Path.cwd() / "logs"
    log_directory.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = log_directory / f"{timestamp}.log"

    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": (
                    "%(asctime)s.%(msecs)03d | "
                    "%(levelname)-8s | "
                    "%(name)s:%(lineno)d | "
                    "%(message)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": log_level,
                "formatter": "standard",
                "stream": "ext://sys.stdout",
            },
            "file": {
                "class": "logging.FileHandler",
                "level": "DEBUG",
                "formatter": "standard",
                "filename": str(log_file),
                "encoding": "utf-8",
            },
        },
        "root": {
            "level": "DEBUG",
            "handlers": ["console", "file"],
        },
    }

    logging.config.dictConfig(logging_config)
