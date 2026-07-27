# Authors: The scikit-learn developers
# SPDX-License-Identifier: BSD-3-Clause

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
import pandas as pd

# Bewertung
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import make_scorer

# Klassifizierer
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF
from sklearn.inspection import DecisionBoundaryDisplay
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

# Pipeline, Normalisierung
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Metrik
import metric as m

names = [
    "Nearest Neighbors",
    "Linear SVM",
    "RBF SVM",
    #"Gaussian Process", # liefert schlechte cv und upper bound warning
    "Decision Tree",
    "Random Forest",
    "Neural Net",
    "AdaBoost",
    "Naive Bayes",
    "QDA",
]

classifiers = [ # um mit MAP@3 metrik bewertet werden zu können muss probability = True gesetzt sein
    KNeighborsClassifier(3),
    SVC(kernel="linear", C=0.025, probability = True, random_state=42),
    SVC(gamma=2, C=1, probability = True, random_state=42),
    #GaussianProcessClassifier(1.0 * RBF(length_scale=1.0, length_scale_bounds=(1e-5, 1e9)), random_state=42),
    DecisionTreeClassifier(max_depth=5, random_state=42),
    RandomForestClassifier(max_depth=5, n_estimators=10, max_features=1, random_state=42),
    MLPClassifier(alpha=1, max_iter=1000, random_state=42),
    AdaBoostClassifier(random_state=42),
    GaussianNB(),
    QuadraticDiscriminantAnalysis(),
]

def train(df: pd.DataFrame):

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
        clf.fit(X_train, y_train)
        #score = clf.score(X_test, y_test)
        #map3_scoring = make_scorer(m.mapk, response_method='predict_proba', k=3)

        # Kreuzvalidierung
        #cv_scores = cross_val_score(clf, X, y, cv=5, scoring=map3_scoring, n_jobs=-1)
        map3_scorer = make_scorer(m.mapk_sklearn, response_method="predict_proba", greater_is_better=True)

        # skf stellt gleiche Klassenanteile in jedem split sicher
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42) 
        cv_scores = cross_val_score(clf, X, y, scoring=map3_scorer, cv=skf, n_jobs=-1)

        print(f"CV MAP@3 (5-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

        # Testset-Bewertung
        y_pred = clf.predict_proba(X_test)
        map3 = m.mapk(y_test, y_pred, 3) # MAP@3 Metric (k = 3)
        print(f"  Test map@3: {map3:.4f}")
