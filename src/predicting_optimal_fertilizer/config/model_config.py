"""Konfigurationsdaten für das Training und die Visualisierung.

Dieses Modul stellt Datenklassen bereit, die zentrale Konfigurationen für das
Machine-Learning-Projekt enthalten:

- Anzahl der Splits für die Kreuzvalidierung,
- Namen der verwendeten Klassifikationsmodelle,
- konfigurierte Klassifikatoren,
- Speicherpfade für trainierte Modelle und Visualisierungen.

Die Klassifikatoren werden so konfiguriert, dass sie für die MAP@3-Bewertung
Wahrscheinlichkeiten liefern können. Dafür wird bei den unterstützten Modellen
insbesondere ``probability=True`` gesetzt.

Hinweis:
    Auskommentierte Modelle bleiben als mögliche Alternativen in der
    Konfiguration erhalten.
"""

from dataclasses import dataclass

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler  # Pipeline, Normalisierung
from sklearn.calibration import CalibratedClassifierCV

from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.ensemble import (
    AdaBoostClassifier,
    GradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import LinearSVC, SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

import optuna
import optunahub


@dataclass
class ModelConfig:
    """Konfiguration für das Training der Machine-Learning-Modelle.

    Attributes:
        cv_n_splits (int): Anzahl der Splits für die stratifizierte
            Kreuzvalidierung.
        names (list[str]): Namen der konfigurierten Klassifikationsmodelle.
        classifiers (list): Instanzen der konfigurierten Klassifikatoren.
        folder (str): Verzeichnis zum Speichern trainierter Modelle.
    """

    cv_n_splits: int = 5
    optuna_n_trials: int = 15
    """Anzahl der Splits für die Kreuzvalidierung."""

    names = [
        "Nearest Neighbors",
        # "Linear SVM",
        # "RBF SVM",
        # "Gaussian Process",  # Liefert schlechte CV-Werte und eine
        # Upper-Bound-Warnung.
        # "Decision Tree",
        # "Random Forest",
        # "Gradient Boosting",
        # "Neural Net",
        # "AdaBoost",
        # "XGBoost",
        # "Naive Bayes",
        # "QDA",
    ]



    classifiers = [
        # Für die MAP@3-Metrik muss bei den unterstützten Klassifikatoren probability=True gesetzt sein.
        # Hinweis: Baum basierte modelle benötigen keine Normalisierung.
        # Normalisierung darf nicht ausgeklammert werden, da es sonst Data Leakage gibt.
        
        make_pipeline(
            StandardScaler(),
            KNeighborsClassifier()
        ),

        # make_pipeline(
        #     StandardScaler(),
        #     CalibratedClassifierCV(
        #         LinearSVC(
        #             C=1,
        #             random_state=42,
        #         ),
        #         cv=3,
        #     ),
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     CalibratedClassifierCV(
        #         SVC(
        #             gamma="scale",
        #             C=1,
        #             random_state=42,
        #         ),
        #         ensemble=False,
        #     ),
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     GaussianProcessClassifier(
        #         1.0 * RBF(
        #             length_scale=1.0,
        #             length_scale_bounds=(1e-5, 1e5),
        #         ),
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     DecisionTreeClassifier(
        #         max_depth=5,
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     RandomForestClassifier(
        #         max_depth=5,
        #         n_estimators=10,
        #         max_features="sqrt",
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     GradientBoostingClassifier(
        #         max_depth=5,
        #         n_estimators=10,
        #         max_features="sqrt",
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     MLPClassifier(
        #         alpha=1,
        #         max_iter=1000,
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     AdaBoostClassifier(
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     XGBClassifier(
        #         max_depth=5,
        #         n_estimators=10,
        #         random_state=42,
        #     )
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     GaussianNB()
        # ),

        # make_pipeline(
        #     StandardScaler(),
        #     QuadraticDiscriminantAnalysis()
        # ),
    ]

    folder: str = "models/"


@dataclass
class PlotConfig:
    """Konfiguration für die Erstellung und Speicherung von Plots.

    Attributes:
        folder (str): Verzeichnis zum Speichern der Visualisierungen.
    """

    folder: str = "plots/"
