from pathlib import Path
from sqlalchemy import create_engine, URL
import pandas as pd # abrufen dauert schon etwas vielleich polars nutzen? (https://pola.rs/)
import psycopg2 # die Bibliothek muss zumindest installiert sein, da sie von create_engine verwendet wird
from enum import Enum
import matplotlib.pyplot as plt
import numpy as np

import predicting_optimal_fertilizer.config as c

class Encoding(Enum):
    label = 1
    oneHot = 2


def load(e: Encoding = Encoding.oneHot):
    print("loading data")

    # ─────── alle datenbank queries einlesen ───────────────────────
    print("─────── read queries ───────")
    queries = {
        sql_file.stem: sql_file.read_text(encoding="utf-8")
        for sql_file in Path("database/queries").glob("*.sql")
    } # Zugriff mit: queries["dateinameOhneEndung"]

    # ─────── verbindung zur datenbank herstellen ───────────────────

        # dialect+driver://username:password@host:port/database
    print("lazy connect to database...")
    engine = create_engine("postgresql+psycopg2://peschlich:peschlich@teachingdb.edvsz.hs-osnabrueck.de:5432/peschlich")

    # ─────── Kategorien einlesen ───────────────────────────────────

    print("read categories from database...")
    crop_categories = pd.read_sql(queries["crop_categories"], engine)
    fertilizer_categories = pd.read_sql(queries["fertilizer_categories"], engine)
    soil_categories = pd.read_sql(queries["soil_categories"], engine)

    print("crop_categories:\n", crop_categories)
    print("fertilizer_categories:\n", fertilizer_categories)
    print("soil_categories:\n", soil_categories)

    # ─────── Daten einlesen ────────────────────────────────────────

    print("read training data from database...")
    match e:
        case Encoding.label:
            train_label_encoded = pd.read_sql(queries["train_label_encoded"], engine)
            print("train_label_encoded:\n", train_label_encoded)
            return train_label_encoded

        case Encoding.oneHot:
            train_one_hot_encoded = pd.read_sql(queries["train_one_hot_encoded"], engine)
            print("train_one_hot_encoded:\n", train_one_hot_encoded)
            return train_one_hot_encoded

        case _:
            print("Invalid option.")

def visulize(df: pd.DataFrame, n: int):
    sample = df.sample(n=n, random_state=42)

    plt.figure()
    plt.scatter(x = sample["nitrogen"],
                y = sample["potassium"],
                s = sample["phosphorous"],
                c = sample["soil_type"],
                cmap = "Dark2",
                alpha = 0.6)

    folder_path = Path(c.plots.folder)
    folder_path.mkdir(parents=True, exist_ok= True)
    plt.savefig(c.plots.folder + "NP.svg", format="svg")
    plt.show
