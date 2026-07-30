# Authors: The scikit-learn developers
# SPDX-License-Identifier: BSD-3-Clause

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

# Daten
import pandas as pd
from sklearn.model_selection import train_test_split

# Bewertung
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import make_scorer

# Pipeline, Normalisierung
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Metrik
import predicting_optimal_fertilizer.metric as m

# Projekt intern
from predicting_optimal_fertilizer.config import models

def train(df: pd.DataFrame, models: models):

    names = models.names
    classifiers = models.classifiers

    print("preprocess data")

    # preprocess dataset, split into training and test part
    y = df["fertilizer_name"]
    X = df.drop(['id', 'fertilizer_name'], axis=1)

    # 80% Training / 20% Test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print("train models")

    # iterate over classifiers
    for name, clf in zip(names, classifiers):

        print(name, ":")

        clf = make_pipeline(StandardScaler(), clf) # StandardScaler() für normalisierung
                                                   # muss in schleife bleiben, sonst dataleakage
        clf.fit(X_train, y_train)
        #score = clf.score(X_test, y_test)
        #map3_scoring = make_scorer(m.mapk, response_method='predict_proba', k=3)

        # Kreuzvalidierung
        #cv_scores = cross_val_score(clf, X, y, cv=5, scoring=map3_scoring, n_jobs=-1)
        map3_scorer = make_scorer(m.mapk_sklearn, response_method="predict_proba", greater_is_better=True)

        # skf stellt gleiche Klassenanteile in jedem split sicher
        skf = StratifiedKFold(n_splits=models.cv_n_splits, shuffle=True, random_state=42)
        cv_scores = cross_val_score(clf, X, y, scoring=map3_scorer, cv=skf, n_jobs=-1)

        print(f"  CV MAP@3 ({models.cv_n_splits}-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

        # Testset-Bewertung
        y_pred = clf.predict_proba(X_test)
        map3 = m.mapk(y_test, y_pred, 3) # MAP@3 Metric (k = 3)
        print(f"  Test map@3: {map3:.4f}")
