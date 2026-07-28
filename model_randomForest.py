import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.ensemble import RandomForestRegressor

from joblib import dump, load # for model serilisation/saving and opening

# Dateiimporte innerhalb dieses Projektes
import data
import config as c

#def train():

print("Training model...")

# Messdaten, also Trainings- bzw. Testdaten einlesen
df = data.load(data.Encoding.label)

# Ziel
y = df["fertilizer_name"]
X = df.drop(['id', 'fertilizer_name'], axis=1)

# 80% Training / 20% Test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Random Forrest Modell
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# train  model
#model.fit(X_train, y_train)
print(model.__class__.__name__)

# ── Kreuzvalidierung (wichtig bei dünner Datenlage) ──────────────────────
cv_scores = cross_val_score(
    model, X, y,
    cv=5, scoring="r2",
    n_jobs=-1,
)
print(f"  CV R² (5-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# ── Testset-Bewertung ────────────────────────────────────────────────────
y_pred = model.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
r2  = r2_score(y_test, y_pred)
print(f"  Test MSE: {mse:.4f}")
print(f"  Test R²:  {r2:.4f}")

# ── Physikalische Plausibilität der Vorhersagen prüfen ───────────────────
neg_frac = (y_pred < 0).mean()
if neg_frac > 0:
    print(f"  Warnung: {neg_frac*100:.1f}% der Testvorhersagen sind negativ!")

# ── Modell speichern ─────────────────────────────────────────────────────
dump(model, c.model.path)
print(f"  Modell gespeichert: {c.model.path}")

# ── Plots ────────────────────────────────────────────────────────────────


#plt.show(block=False)

# end train

