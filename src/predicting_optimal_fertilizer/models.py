"""Trainiert und bewertet verschiedene Machine-Learning-Modelle.

Dieses Modul stellt Funktionen bereit, um:

- die Eingabedaten in Trainings- und Testdaten aufzuteilen,
- verschiedene Klassifikationsmodelle zu trainieren,
- eine Standardisierung der Eingabedaten innerhalb einer Pipeline
  durchzuführen,
- die Modelle mithilfe einer stratifizierten Kreuzvalidierung zu bewerten,
- die Modelle anhand der MAP@3-Metrik auf dem Testdatensatz zu bewerten.

Die Ergebnisse der einzelnen Verarbeitungsschritte und Modellbewertungen
werden über den Modul-Logger protokolliert.

Authors:
    The scikit-learn developers

License:
    SPDX-License-Identifier: BSD-3-Clause
"""

from pathlib import Path

import joblib

import logging

import pandas as pd  # Daten
from sklearn.metrics import make_scorer  # Bewertung
from sklearn.model_selection import (  # Bewertung
    StratifiedKFold,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import make_pipeline  # Pipeline, Normalisierung
from sklearn.preprocessing import StandardScaler  # Pipeline, Normalisierung

import predicting_optimal_fertilizer.metric as m  # Metrik
from predicting_optimal_fertilizer.config.model_config import ModelConfig


logger = logging.getLogger(__name__)

MODEL_DIRECTORY = Path("artifacts/models") # Pfad für die Speicherung der trainierten Modelle


def train(df: pd.DataFrame, model_config: ModelConfig) -> None:
    """Trainiert und bewertet mehrere Klassifikationsmodelle.

    Die Daten werden zunächst in Trainings- und Testdaten aufgeteilt.
    Anschließend wird für jedes übergebene Modell eine Pipeline mit
    StandardScaler erstellt und trainiert. Die Bewertung erfolgt über eine
    stratifizierte Kreuzvalidierung sowie über die MAP@3-Metrik auf dem
    Testdatensatz.

    Args:
        df (pd.DataFrame): DataFrame mit den Trainingsdaten. Die Spalten
            ``id`` und ``fertilizer_name`` werden speziell behandelt.
        models (models): Konfiguration der zu trainierenden Modelle. Die
            Konfiguration enthält die Modellnamen, die Klassifikatoren und die
            Anzahl der Folds für die Kreuzvalidierung.

    Returns:
        None: Die Ergebnisse werden über den Logger ausgegeben.
    """
    names = model_config.names
    classifiers = model_config.classifiers

    logger.info("Preprocess data...")

    # Preprocess dataset, split into training and test part
    y = df["fertilizer_name"]
    x = df.drop(["id", "fertilizer_name"], axis=1)

    # 80 % Training / 20 % Test
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=42,
    )

    logger.info(
        "Data split completed: %d training samples, %d test samples.",
        len(x_train),
        len(x_test),
    )

    logger.info("Model training started for %d models.", len(classifiers))

    # Iterate over classifiers
    for name, clf in zip(names, classifiers):
        logger.info("Training model '%s'.", name)
        logger.debug("params: %s", clf.get_params())

        clf = make_pipeline(
            StandardScaler(),
            clf,
        )
        # StandardScaler() für Normalisierung
        # muss in der Schleife bleiben, sonst Data Leakage

        clf.fit(x_train, y_train)

        # score = clf.score(X_test, y_test)
        # map3_scoring = make_scorer(
        #     m.mapk,
        #     response_method="predict_proba",
        #     k=3,
        # )

        # Kreuzvalidierung
        # cv_scores = cross_val_score(
        #     clf,
        #     X,
        #     y,
        #     cv=5,
        #     scoring=map3_scoring,
        #     n_jobs=-1,
        # )

        map3_scorer = make_scorer(
            m.mapk_sklearn,
            response_method="predict_proba",
            greater_is_better=True,
        )

        # StratifiedKFold stellt gleiche Klassenanteile in jedem Split sicher
        skf = StratifiedKFold(
            n_splits=model_config.cv_n_splits,
            shuffle=True,
            random_state=42,
        )

        cv_scores = cross_val_score(
            clf,
            x,
            y,
            scoring=map3_scorer,
            cv=skf,
            n_jobs=-1,
        )

        logger.info(
            "Model '%s': CV MAP@3 (%d-fold): %.4f ± %.4f",
            name,
            model_config.cv_n_splits,
            cv_scores.mean(),
            cv_scores.std(),
        )

        # Testset-Bewertung
        y_pred = clf.predict_proba(x_test)
        map3 = m.mapk(y_test, y_pred, 3)  # MAP@3 Metric (k = 3)

        logger.info(
            "Model '%s': Test MAP@3: %.4f",
            name,
            map3,
        )

        # Speicherung der trainierten Modelle
        MODEL_DIRECTORY.mkdir(parents=True, exist_ok=True)

        safe_name = (
            name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        model_path = MODEL_DIRECTORY / f"{safe_name}.joblib"

        joblib.dump(clf, model_path)

        logger.info(
            "Model '%s' saved to '%s'.",
            name,
            model_path,
        )