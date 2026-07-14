"""
Synthetic Titanic-style passenger data generator (PROJECT.md fallback)
======================================================================

What this is for:
    The fallback data path for PROJECT.md's Titanic end-to-end mini-project,
    for when you don't have a Kaggle account or an internet connection. It
    generates 400 synthetic passenger rows shaped loosely like the real
    Titanic dataset: survival probability depends on sex, ticket class, and
    age (women, 1st class, and younger passengers survive more often), and
    some `Age`/`Embarked` values are deliberately missing so the cleaning
    step in PROJECT.md Step 2 still has real work to do.

    It is fully seeded (`random_state=42`), so it writes the exact same
    400 rows every time, on any machine.

How to run it:
    python phase-03-ml-fundamentals/generate_synthetic_passengers.py

What success looks like:
    Writes `passengers.csv` next to this script and prints:
        Wrote ...passengers.csv: 400 rows

    Do NOT commit the generated `passengers.csv` — only this generator
    script belongs in git, the same way this repo avoids committing
    generated/downloaded data files.
"""

from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.RandomState(42)
n = 400

pclass = rng.choice([1, 2, 3], size=n, p=[0.2, 0.3, 0.5])
sex = rng.choice(["male", "female"], size=n, p=[0.65, 0.35])
age = np.clip(rng.normal(30, 14, size=n), 0.5, 80).round(1)
sibsp = rng.choice([0, 1, 2, 3], size=n, p=[0.6, 0.25, 0.1, 0.05])
parch = rng.choice([0, 1, 2], size=n, p=[0.75, 0.15, 0.1])
fare = np.clip(rng.normal(35 - (pclass * 8), 15, size=n), 4, 250).round(2)
embarked = rng.choice(["S", "C", "Q"], size=n, p=[0.7, 0.2, 0.1])

# Survival probability shaped like the real Titanic effect: women, higher
# class, and younger passengers survive more often.
p_survive = (
    0.5
    + 0.35 * (sex == "female")
    - 0.15 * (pclass == 3)
    + 0.08 * (pclass == 1)
    - 0.002 * age
)
p_survive = np.clip(p_survive, 0.05, 0.95)
survived = (rng.random(n) < p_survive).astype(int)

df = pd.DataFrame({
    "PassengerId": range(1, n + 1),
    "Survived": survived,
    "Pclass": pclass,
    "Sex": sex,
    "Age": age,
    "SibSp": sibsp,
    "Parch": parch,
    "Fare": fare,
    "Embarked": embarked,
})

# Sprinkle in missing values, like the real dataset has: ~15% missing Age,
# 2 missing Embarked.
missing_age_idx = rng.choice(n, size=int(n * 0.15), replace=False)
df.loc[missing_age_idx, "Age"] = np.nan
missing_emb_idx = rng.choice(n, size=2, replace=False)
df.loc[missing_emb_idx, "Embarked"] = np.nan

out_path = Path(__file__).parent / "passengers.csv"
df.to_csv(out_path, index=False)
print(f"Wrote {out_path}: {len(df)} rows")
