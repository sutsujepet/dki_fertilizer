"""Lädt, verarbeitet und visualisiert Daten für das Fertilizer-Projekt.

Dieses Modul stellt Funktionen bereit, um:

- SQL-Abfragen aus dem Projektverzeichnis zu laden,
- eine Verbindung zur PostgreSQL-Datenbank herzustellen,
- Kategorie- und Trainingsdaten abzurufen,
- Trainingsdaten wahlweise als Label- oder One-Hot-Encoding zu laden,
- eine Stichprobe der Daten zu visualisieren.

Das Logging erfolgt über den Modul-Logger. Die zentrale Konfiguration des
Loggings muss vor dem Aufruf der Funktionen durch das aufrufende Modul
erfolgen.
"""

import logging
from enum import Enum
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd  # Abrufen dauert schon etwas, vielleicht Polars nutzen? (https://pola.rs/)
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

import predicting_optimal_fertilizer.config.model_config as model_config

from dython import nominal

logger = logging.getLogger(__name__)


class Encoding(Enum):
    """Verfügbare Kodierungsverfahren für die Trainingsdaten."""

    LABEL = 1
    ONE_HOT = 2


def _log_dataframe_info(name: str, dataframe: pd.DataFrame) -> None:
    """Loggt eine kompakte Zusammenfassung eines DataFrames.

    Args:
        name (str): Bezeichnung des DataFrames.
        dataframe (pd.DataFrame): DataFrame, dessen Informationen geloggt
            werden sollen.
    """
    logger.info(
        "Loaded '%s': %d rows, %d columns.",
        name,
        len(dataframe),
        len(dataframe.columns),
    )

    logger.debug(
        "Columns of '%s': %s",
        name,
        list(dataframe.columns),
    )


def _load_queries(query_directory: Path) -> dict[str, str]:
    """Lädt alle SQL-Dateien aus dem angegebenen Verzeichnis.

    Args:
        query_directory (Path): Verzeichnis, in dem nach SQL-Dateien gesucht
            werden soll.

    Returns:
        dict[str, str]: Ein Dictionary mit den Dateinamen ohne Endung als
            Schlüssel und den SQL-Abfragen als Werten.

    Raises:
        FileNotFoundError: Wenn das Abfrageverzeichnis nicht existiert oder
            keine SQL-Dateien gefunden werden.
    """
    logger.debug("Reading SQL queries from '%s'.", query_directory)

    if not query_directory.exists():
        logger.error("Query directory does not exist: '%s'.", query_directory)
        raise FileNotFoundError(query_directory)

    queries = {
        sql_file.stem: sql_file.read_text(encoding="utf-8")
        for sql_file in query_directory.glob("*.sql")
    }

    if not queries:
        logger.error("No SQL query files found in '%s'.", query_directory)
        raise FileNotFoundError(
            f"No SQL query files found in {query_directory}"
        )

    logger.info("Loaded %d SQL queries.", len(queries))
    logger.debug("Available queries: %s", sorted(queries))

    return queries


def _create_database_engine() -> Engine:
    """Erstellt eine Verbindung zur PostgreSQL-Datenbank.

    Returns:
        Engine: SQLAlchemy-Datenbank-Engine.

    Raises:
        Exception: Wenn die Datenbank-Engine nicht erstellt werden kann.
    """
    logger.info("Creating database engine.")

    # Besser: Zugangsdaten über Umgebungsvariablen oder eine Secret-Verwaltung
    database_url = (
        "postgresql+psycopg2://"
        "peschlich:peschlich@"
        "teachingdb.edvsz.hs-osnabrueck.de:5432/"
        "peschlich"
    )

    try:
        engine = create_engine(database_url)
        logger.info("Database engine created successfully.")
        return engine
    except Exception:
        logger.exception("Could not create database engine.")
        raise


def load(e: Encoding = Encoding.ONE_HOT) -> pd.DataFrame:
    """Lädt Kategorien und Trainingsdaten aus der Datenbank.

    Args:
        e (Encoding): Kodierung der Trainingsdaten. Unterstützt werden
            ``Encoding.LABEL`` und ``Encoding.ONE_HOT``.

    Returns:
        pd.DataFrame: Die geladenen Trainingsdaten.

    Raises:
        ValueError: Wenn eine nicht unterstützte Kodierung übergeben wird.
        FileNotFoundError: Wenn SQL-Abfragen fehlen.
        Exception: Wenn ein Fehler beim Zugriff auf die Datenbank auftritt.
    """
    logger.info("Starting data loading with encoding '%s'.", e.name)

    query_directory = Path("database/queries")
    queries = _load_queries(query_directory)
    engine = _create_database_engine()

    try:
        logger.info("Reading category data from database.")

        crop_categories = pd.read_sql(
            queries["crop_categories"],
            engine,
        )
        fertilizer_categories = pd.read_sql(
            queries["fertilizer_categories"],
            engine,
        )
        soil_categories = pd.read_sql(
            queries["soil_categories"],
            engine,
        )

        _log_dataframe_info("crop_categories", crop_categories)
        _log_dataframe_info("fertilizer_categories", fertilizer_categories)
        _log_dataframe_info("soil_categories", soil_categories)

        query_name = {
            Encoding.LABEL: "train_label_encoded",
            Encoding.ONE_HOT: "train_one_hot_encoded",
        }.get(e)

        if query_name is None:
            logger.warning("Unsupported encoding selected: '%s'.", e)
            raise ValueError(f"Unsupported encoding: {e}")

        logger.info("Reading training data using query '%s'.", query_name)

        dataframe = pd.read_sql(
            queries[query_name],
            engine,
        )

        _log_dataframe_info(query_name, dataframe)
        logger.info("Data loading completed successfully.")

        return dataframe

    except KeyError as exception:
        logger.exception(
            "Required SQL query is missing: '%s'.",
            exception.args[0],
        )
        raise

    except Exception:
        logger.exception("An error occurred while loading data.")
        raise

    finally:
        logger.debug("Disposing database engine.")
        engine.dispose()


def visualize(df: pd.DataFrame, n: int) -> None:
    """Visualisiert eine Stichprobe eines labelencodiertden DataFrames.

    Args:
        df (pd.DataFrame): Labelencodiertes DataFrame, aus dem eine Stichprobe visualisiert
            werden soll.
        n (int): Anzahl der Datensätze, die für die Visualisierung verwendet
            werden sollen.
    """

    #dfs = df.sample(n=n, random_state=42).drop(["id"])
    dfs = df.drop(["id"], axis=1)

    folder_path = Path(model_config.PlotConfig.folder)
    folder_path.mkdir(parents=True, exist_ok=True)

    nominal.associations(
        dataset=dfs,
        nominal_columns=["crop_type", "soil_type", "fertilizer_name"], # Spalten, die Kategorisch sind
        #mark_columns=True,
        figsize=(10,10),
        filename=model_config.PlotConfig.folder + "associations.svg"
    )
