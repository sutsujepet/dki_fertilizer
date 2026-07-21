from dataclasses import dataclass

@dataclass
class model:
    architecture: str               = "random_forest"
    #architecture: str               = "physics_supported_xgboost"
    path: str                       = architecture + "_model.joblib"

@dataclass
class plots:
    folder: str                     = "plots/" + model.architecture +"/"
