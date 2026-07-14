# Mini-project: Titanic end-to-end

Do this after all four exercises in `exercises/` print `All checks passed!`.

## What you're building

A complete, honest ML (Machine Learning) workflow on the classic Titanic
dataset: predict whether a passenger survived from their ticket class, age,
sex, and family details. "Honest" is the operative word — the acceptance
criteria below exist specifically to catch the mistakes that make a project
look better than it actually is (evaluating on training data, leaking test-set
information into preprocessing). You'll write your own script(s) for this —
nothing is provided as a starter, the same way `PROJECT.md` works in earlier
phases.

## Step 1: Get the data

**Primary path — Kaggle.** Download `train.csv` from the
[Kaggle Titanic competition](https://www.kaggle.com/c/titanic/data) (free
Kaggle account required — sign up if you haven't). Save it as `passengers.csv`
in this project's own folder (a new folder you create, separate from
`exercises/`). It has columns including `PassengerId`, `Survived` (the label:
0 or 1), `Pclass` (1st/2nd/3rd class), `Name`, `Sex`, `Age`, `SibSp` (siblings/
spouses aboard), `Parch` (parents/children aboard), `Fare`, and `Embarked`
(port of embarkation).

**Fallback path — no Kaggle account, or offline.** Generate a synthetic
stand-in with the script below. It's seeded (`random_state=42`), so it
produces the exact same 400 rows every time you run it, with survival
probabilities loosely shaped like the real effect (women, 1st class, and
younger passengers survive more often) plus some deliberately missing `Age`/
`Embarked` values, so the cleaning step below still has real work to do. Save
this as a small script (e.g. `generate_synthetic_passengers.py`) in your
project folder, run it once, and it writes `passengers.csv` next to it — do
**not** commit the generated CSV (Comma-Separated Values) itself, only the generator script, the same
way this repo avoids committing large/generated data files.

```python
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

# Sprinkle in missing values, like the real dataset has.
missing_age_idx = rng.choice(n, size=int(n * 0.15), replace=False)
df.loc[missing_age_idx, "Age"] = np.nan
missing_emb_idx = rng.choice(n, size=2, replace=False)
df.loc[missing_emb_idx, "Embarked"] = np.nan

df.to_csv("passengers.csv", index=False)
print(f"Wrote passengers.csv: {len(df)} rows")
```

## Step 2: Clean the data

Apply Phase 02's cleaning playbook (`LESSON.md` section 3 in that phase),
specifically:

- **Missing `Age`.** Don't drop these rows — `Age` is often 15-20% missing on
  the real dataset, and dropping that many rows throws away useful data. Fill
  with the **median Age computed from the training set only** (see Step 5's
  leakage warning — this is the first place leakage can sneak in).
- **Missing `Embarked`.** Fill with the training set's most common value (the
  mode).
- **Drop columns you won't use as features**, at minimum `PassengerId` (an
  arbitrary row identifier, not a real feature) and `Name`/`Ticket`/`Cabin` if
  present and mostly unique text (unless you use `Name` for feature
  engineering in Step 3 — see the stretch goal).
- **Encode categorical columns.** `Sex` and `Embarked` are text; models need
  numbers. `pd.get_dummies(df[["Sex", "Embarked"]])` (one-hot encoding) or a
  manual mapping (`{"male": 0, "female": 1}`) both work — either way, document
  which you chose in `FINDINGS.md`.

## Step 3: Engineer at least 2 features

Add at least two new columns derived from the existing ones — this is the
step that separates "ran a model on raw columns" from "understood the data
enough to help the model." Two solid, dataset-agnostic choices (both work on
the real Kaggle data and the synthetic fallback):

- **`FamilySize`** = `SibSp + Parch + 1` (the passenger themself) — the raw
  `SibSp`/`Parch` counts are noisier signals individually than "how many
  people, total, was this passenger traveling with."
- **`IsAlone`** = `1` if `FamilySize == 1` else `0` — solo travelers had a
  meaningfully different survival pattern than people traveling with family,
  a relationship a raw family-size number doesn't make as easy for a simple
  model (like `LogisticRegression`) to pick up on directly.

If you downloaded the real Kaggle data (which includes `Name`), a good third
feature is **`Title`** extracted from the name string (e.g. "Mr.", "Mrs.",
"Miss.", "Master." — via a regex or `.str.extract()`), which captures social
status/age/sex information more cleanly than those columns do individually.
This only works on the real dataset — skip it if you're on the synthetic
fallback, which has no `Name` column.

## Step 4: Try 3 models

Using the same train/test split for all three (so the comparison is fair),
train and evaluate:

1. `LogisticRegression` (Exercise 3)
2. `DecisionTreeClassifier` (Exercise 4) — try 2-3 different `max_depth`
   values given what you learned about overfitting, don't just use the
   default (unlimited) depth.
3. `KNeighborsClassifier` (Exercise 1)

Report accuracy, precision, recall, and F1 score (all covered in
`LESSON.md` section 4) for each model on the test set — not just accuracy,
since Exercise 3 already showed you why that alone can mislead.

## Step 5: Pick a model by cross-validation

**Don't pick your final model by eyeballing a single train/test split** — a
single split can make one model look better than another by chance. Instead,
use `cross_val_score` (5-fold cross-validation: the training data is split
into 5 chunks, each model trains on 4 and validates on the 5th, five times,
rotating which chunk is held out) on your **training set only**, and pick
whichever model has the best average cross-validation score:

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy")
print(scores.mean(), scores.std())
```

Only after picking a model this way do you evaluate it once, honestly, on the
untouched test set — that final number is the one you report in
`FINDINGS.md`, and it should be the ONLY time your chosen model ever touches
the test set.

**No test-set leakage — the single most important rule in this project.**
Every preprocessing step that "learns" something from data (the median `Age`
to fill missing values with, the mean/scale for any feature scaling you add
as a stretch goal) must be **fit on the training set only**, then applied
(not re-fit) to the test set. Concretely:

```python
# WRONG — leaks test-set information into the median used to fill training data:
median_age = df["Age"].median()          # computed on the WHOLE dataset
df["Age"] = df["Age"].fillna(median_age)
X_train, X_test, y_train, y_test = train_test_split(...)

# RIGHT — split first, then fit only on the training set:
X_train, X_test, y_train, y_test = train_test_split(...)
median_age = X_train["Age"].median()     # computed on TRAINING data only
X_train["Age"] = X_train["Age"].fillna(median_age)
X_test["Age"] = X_test["Age"].fillna(median_age)   # reuse the SAME value, don't recompute
```

The bug in the first version is subtle: the test set's own ages influenced
the fill value used on the training set, so the test set is no longer truly
"unseen" — your evaluation number is quietly optimistic in a way that won't
reproduce on genuinely new data.

## Step 6: Write `FINDINGS.md`

A short write-up (in this project's own folder, separate from this
`PROJECT.md`) covering:

- **What worked** — which model(s) performed best, and your best guess at why
  (e.g. "Sex and Pclass were clearly the strongest signals, which fits the
  historical 'women and children first' policy").
- **Honest metrics** — the test-set accuracy, precision, recall, and F1 for
  your final chosen model, plus the cross-validation mean/std you used to
  pick it. Report numbers you actually got, not rounded-up guesses.
- **What you'd try next** — at least 2 concrete ideas (e.g. "extract `Title`
  from `Name` if I only used the synthetic fallback," "try
  `RandomForestClassifier`," "tune `max_depth` more systematically with
  `GridSearchCV`").

## Acceptance criteria

- [ ] `passengers.csv` (real or synthetic) is cleaned: no remaining missing
      values in the columns you use as features.
- [ ] At least 2 engineered features exist (`FamilySize` and `IsAlone` at
      minimum) beyond the raw columns.
- [ ] 3 models are trained and compared on the SAME train/test split, with
      accuracy, precision, recall, and F1 reported for each — not accuracy
      alone.
- [ ] The final model is chosen using 5-fold cross-validation on the training
      set (`cross_val_score`), not by eyeballing test-set performance across
      models.
- [ ] **No test-set leakage:** every fitted preprocessing value (median/mode
      fill values, any scaler) is fit on the training set only and reused
      (not refit) on the test set. You can point to exactly where in your
      code the split happens relative to where you compute fill values.
- [ ] `FINDINGS.md` exists and covers what worked, honest metrics, and what
      you'd try next.
- [ ] The synthetic-data generator script (if you used the fallback) is
      committed; the generated `passengers.csv` itself is NOT committed.

## Stretch goals (optional)

- [ ] **`Title` feature.** If you used the real Kaggle data, extract `Title`
      from `Name` as a third engineered feature and check whether it improves
      cross-validation scores over `FamilySize`/`IsAlone` alone.
- [ ] **`RandomForestClassifier`.** Add a fourth model — an ensemble of many
      decision trees — and see whether it beats your best of the original 3.
- [ ] **Confusion matrix plot.** Use `matplotlib` (or
      `sklearn.metrics.ConfusionMatrixDisplay`) to plot your final model's
      confusion matrix on the test set, saved to a PNG (Portable Network
      Graphics) file, and describe in `FINDINGS.md` what kind of mistake it
      makes most.
