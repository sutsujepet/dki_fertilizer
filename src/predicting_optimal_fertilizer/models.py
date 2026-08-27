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

import optuna
import optunahub

import logging

import pandas as pd  # Daten
from sklearn.metrics import make_scorer  # Bewertung
from sklearn.model_selection import (  # Bewertung
    StratifiedKFold,
    cross_val_score,
    train_test_split,
)

from sklearn.pipeline import make_pipeline  # Pipeline, Normalisierung
from sklearn.base import clone
from sklearn.pipeline import Pipeline

import predicting_optimal_fertilizer.metric as m  # Metrik
from predicting_optimal_fertilizer.config.model_config import ModelConfig


logger = logging.getLogger(__name__)

MODEL_DIRECTORY = Path("artifacts/models") # Pfad für die Speicherung der trainierten Modelle


def optimize_knn(clf: Pipeline,
    x_train: pd.DataFrame,
    y_train: pd.Series,
    model_config: ModelConfig,
):

    """Optimiert den KNeighborsClassifier mit Optuna."""

    map3_scorer = make_scorer(
        m.mapk_sklearn,
        response_method="predict_proba",
        greater_is_better=True,
    )

    skf = StratifiedKFold(
        n_splits=model_config.cv_n_splits,
        shuffle=True,
        random_state=42,
    )

    def objective(trial: optuna.Trial) -> float:
        trial_clf = clone(clf)

        trial_clf.set_params(
            kneighborsclassifier__n_neighbors=trial.suggest_int(
                "n_neighbors",
                1000,
                10000,
            ),
            kneighborsclassifier__weights=trial.suggest_categorical(
                "weights",
                ["uniform", "distance"],
            ),
            kneighborsclassifier__metric=trial.suggest_categorical(
                "metric",
                ["euclidean", "manhattan"],
            ),
        )

        logger.info(
            "Optuna trial %d: n_neighbors=%d, weights=%s, metric=%s",
            trial.number,
            trial_clf.get_params()["kneighborsclassifier__n_neighbors"],
            trial_clf.get_params()["kneighborsclassifier__weights"],
            trial_clf.get_params()["kneighborsclassifier__metric"],
        )

        cv_scores = cross_val_score(
            trial_clf,
            x_train,
            y_train,
            scoring=map3_scorer,
            cv=skf,
            n_jobs=-1,
        )

        logger.info(
            "Optuna trial %d finished: MAP@3=%.4f | n_neighbors=%d, weights=%s | metric=%s",
            trial.number,
            cv_scores.mean(),
            trial_clf.get_params()["kneighborsclassifier__n_neighbors"],
            trial_clf.get_params()["kneighborsclassifier__weights"],
            trial_clf.get_params()["kneighborsclassifier__metric"],
        )

        return cv_scores.mean()

    module = optunahub.load_module(
        package="samplers/auto_sampler"
    )

    study = optuna.create_study(
        direction="maximize",
        sampler=module.AutoSampler(),
    )

    study.optimize(
        objective,
        n_trials=model_config.optuna_n_trials,
    )

    logger.info(
        "Best KNN CV MAP@3: %.4f",
        study.best_value,
    )

    logger.info(
        "Best KNN parameters: %s",
        study.best_params,
    )

    best_clf = clone(clf)

    best_clf.set_params(
        kneighborsclassifier__n_neighbors=study.best_params[
            "n_neighbors"
        ],
        kneighborsclassifier__weights=study.best_params[
            "weights"
        ],
        kneighborsclassifier__metric=study.best_params[
            "metric"
        ],
    )

    return best_clf

def optimize_linear_svm(
    clf: Pipeline,
    x_train: pd.DataFrame,
    y_train: pd.Series,
    model_config: ModelConfig,
):
    """Optimiert den LinearSVC mit Optuna."""

    map3_scorer = make_scorer(
        m.mapk_sklearn,
        response_method="predict_proba",
        greater_is_better=True,
    )

    skf = StratifiedKFold(
        n_splits=model_config.cv_n_splits,
        shuffle=True,
        random_state=42,
    )

    def objective(trial: optuna.Trial) -> float:
        trial_clf = clone(clf)

        trial_clf.set_params(
            calibratedclassifiercv__estimator__C=trial.suggest_float(
                "C",
                1e-4,
                1e3,
                log=True,
            ),
        )

        logger.info(
            "Optuna trial %d: C=%.6f",
            trial.number,
            trial_clf.get_params()[
                "calibratedclassifiercv__estimator__C"
            ],
        )

        cv_scores = cross_val_score(
            trial_clf,
            x_train,
            y_train,
            scoring=map3_scorer,
            cv=skf,
            n_jobs=-1,
        )

        score = cv_scores.mean()

        logger.info(
            "Optuna trial %d finished: MAP@3=%.4f | C=%.6f",
            trial.number,
            score,
            trial_clf.get_params()[
                "calibratedclassifiercv__estimator__C"
            ],
        )

        return score

    module = optunahub.load_module(
        package="samplers/auto_sampler"
    )

    study = optuna.create_study(
        direction="maximize",
        sampler=module.AutoSampler(),
    )

    study.optimize(
        objective,
        # n_trials=model_config.optuna_n_trials,
        n_trials=1,
        timeout=8 * 60 * 60,
    )

    logger.info(
        "Best Linear SVM CV MAP@3: %.4f",
        study.best_value,
    )

    logger.info(
        "Best Linear SVM parameters: %s",
        study.best_params,
    )

    best_clf = clone(clf)

    best_clf.set_params(
        calibratedclassifiercv__estimator__C=study.best_params["C"],
    )

    return best_clf


def optimize_rbf_svm(
    clf: Pipeline,
    x_train: pd.DataFrame,
    y_train: pd.Series,
    model_config: ModelConfig,
):
    """Optimiert eine RBF-SVM mit Optuna."""

    # Für die Optuna-Suche maximal 20.000 Trainingspunkte verwenden
    if len(x_train) > 20_000:
        x_train, _, y_train, _ = train_test_split(
            x_train,
            y_train,
            train_size=20_000,
            stratify=y_train,
            random_state=42,
        )

    map3_scorer = make_scorer(
        m.mapk_sklearn,
        response_method="predict_proba",
        greater_is_better=True,
    )

    skf = StratifiedKFold(
        n_splits=model_config.cv_n_splits,
        shuffle=True,
        random_state=42,
    )

    def objective(trial: optuna.Trial) -> float:
        trial_clf = clone(clf)

        trial_clf.set_params(
            calibratedclassifiercv__estimator__C=trial.suggest_float(
                "C",
                1e-4,
                1e3,
                log=True,
            ),
            # calibratedclassifiercv__estimator__gamma=trial.suggest_float(
            #     "gamma",
            #     1e-5,
            #     1e1,
            #     log=True,
            # ),
        )

        logger.info(
            "Optuna trial %d: C=%.6f",
            trial.number,
            trial_clf.get_params()[
                "calibratedclassifiercv__estimator__C"
            ],
            # trial_clf.get_params()[
            #     "calibratedclassifiercv__estimator__gamma"
            # ],
        )

        cv_scores = cross_val_score(
            trial_clf,
            x_train,
            y_train,
            scoring=map3_scorer,
            cv=skf,
            n_jobs=-1,
        )

        score = cv_scores.mean()

        logger.info(
            "Optuna trial %d finished: MAP@3=%.4f | C=%.6f",
            trial.number,
            score,
            trial_clf.get_params()[
                "calibratedclassifiercv__estimator__C"
            ],
            # trial_clf.get_params()[
            #     "calibratedclassifiercv__estimator__gamma"
            # ],
        )

        return score

    module = optunahub.load_module(
        package="samplers/auto_sampler"
    )

    study = optuna.create_study(
        direction="maximize",
        sampler=module.AutoSampler(),
    )

    study.optimize(
        objective,
        # n_trials=model_config.optuna_n_trials,
        n_trials=5,
        timeout=10*60*60,
    )

    logger.info(
        "Best RBF SVM CV MAP@3: %.4f",
        study.best_value,
    )

    logger.info(
        "Best RBF SVM parameters: %s",
        study.best_params,
    )

    best_clf = clone(clf)

    best_clf.set_params(
        calibratedclassifiercv__estimator__C=study.best_params["C"],
        # calibratedclassifiercv__estimator__gamma=study.best_params["gamma"],
    )

    return best_clf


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
        stratify=y,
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

        # Optuna
        if name == "Nearest Neighbors":
            logger.info("Starting Optuna optimization for '%s'.", name)

            clf = optimize_knn(
                clf,
                x_train,
                y_train,
                model_config,
            )

            logger.info(
                "Optimized params: %s",
                clf.get_params(),
            )

        if name == "Linear SVM":
                    logger.info("Starting Optuna optimization for '%s'.", name)
        
                    clf = optimize_linear_svm(
                        clf,
                        x_train,
                        y_train,
                        model_config,
                    )
        
                    logger.info(
                        "Optimized params: %s",
                        clf.get_params(),
                    )
        
        if name == "RBF SVM":
            logger.info("Starting Optuna optimization for '%s'.", name)

            clf = optimize_rbf_svm(
                clf,
                x_train,
                y_train,
                model_config,
            )

            logger.info(
                "Optimized params: %s",
                clf.get_params(),
            )

        clf.fit(x_train, y_train)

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
            x_train,
            y_train,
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