from dataclasses import dataclass

# Klassifizierer
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

@dataclass
class models:

    cv_n_splits: int = 5    # Anzahl der Splits für Kreuzvalidierung

    names = [
        "Nearest Neighbors",
        "Linear SVM",
        "RBF SVM",
        #"Gaussian Process", # liefert schlechte cv und upper bound warning
        "Decision Tree",
        "Random Forest",
        "Gradient Boosting",
        "Neural Net",
        "AdaBoost",
        "XGBoost",
        "Naive Bayes",
        "QDA",
    ]

    classifiers = [ # um mit MAP@3 metrik bewertet werden zu können muss probability = True gesetzt sein
        KNeighborsClassifier(3),
        SVC(kernel="linear", C=0.025, probability = True, random_state=42),
        SVC(gamma=2, C=1, probability = True, random_state=42),
        #GaussianProcessClassifier(1.0 * RBF(length_scale=1.0, length_scale_bounds=(1e-5, 1e9)), random_state=42),
        DecisionTreeClassifier(max_depth=5, random_state=42),
        RandomForestClassifier(max_depth=5, n_estimators=10, max_features='sqrt', random_state=42),
        GradientBoostingClassifier(max_depth=5, n_estimators=10, max_features='sqrt', random_state=42),
        MLPClassifier(alpha=1, max_iter=1000, random_state=42),
        AdaBoostClassifier(random_state=42),
        XGBClassifier(max_depth=5, n_estimators=10, random_state=42),
        GaussianNB(),
        QuadraticDiscriminantAnalysis(),
        
    ]

    folder: str = "models/"

@dataclass
class plots:
    folder: str                     = "plots/"
