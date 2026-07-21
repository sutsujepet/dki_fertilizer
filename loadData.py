from pathlib import Path
from sqlalchemy import create_engine, URL
import pandas as pd # abrufen dauert schon etwas vielleich polars nutzen? (https://pola.rs/)
import psycopg2 # muss zumindest installiert sein, da sie von create_engine verwendet wird 
from enum import Enum

# - - - - alle datenbank queries einlesen

queries = {
    sql_file.stem: sql_file.read_text(encoding="utf-8")
    for sql_file in Path("database/queries").glob("*.sql")
} # Zugriff mit: queries["dateinameOhneEndung"]

# - - - - verbindung zur datenbank herstellen

    # dialect+driver://username:password@host:port/database
engine = create_engine("postgresql+psycopg2://peschlich:peschlich@teachingdb.edvsz.hs-osnabrueck.de:5432/peschlich")

# - - - - Kategorien einlesen

crop_categories = pd.read_sql(queries["crop_categories"], engine)
fertilizer_categories = pd.read_sql(queries["fertilizer_categories"], engine)
soil_categories = pd.read_sql(queries["soil_categories"], engine)

print("crop_categories:\n", crop_categories)
print("fertilizer_categories:\n", fertilizer_categories)
print("soil_categories:\n", soil_categories)

# - - - - Daten einlesen

class Encoding(Enum):
    label = 1
    oneHot = 2

e = Encoding.oneHot

match e:
    case Encoding.label:
        train_label_encoded = pd.read_sql(queries["train_label_encoded"], engine)
        print("train_label_encoded:\n", train_label_encoded)

    case Encoding.oneHot:
        train_one_hot_encoded = pd.read_sql(queries["train_one_hot_encoded"], engine)
        print("train_one_hot_encoded:\n", train_one_hot_encoded)
    case _:
        print("Invalid option.")