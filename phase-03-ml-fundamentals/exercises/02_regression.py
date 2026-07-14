"""
Exercise 2: Regression — California housing + Linear Regression
==================================================================

What this teaches:
    The regression half of LESSON.md section 3: predicting a NUMBER (median
    house value for a block of houses) instead of a category, using
    `LinearRegression`. You'll fit a model, then measure it with the two
    metrics that make sense for numbers instead of categories: MAE (Mean
    Absolute Error -- the average size of your prediction errors, in the
    same units as the label) and R-squared (R2, the coefficient of
    determination -- the fraction of the label's variation your model
    explains, from roughly 0 to 1).

    Dataset: `fetch_california_housing()`, a real (if dated) dataset of
    ~20,000 California housing blocks from the 1990 census, with features
    like median income, house age, and average rooms per household, and a
    label of median house value (in units of $100,000s). This exercise
    SUBSAMPLES it to 2,000 rows for speed -- you don't need all 20,000 to see
    a linear model work.

How to run it:
    python phase-03-ml-fundamentals/exercises/02_regression.py

What success looks like:
    Prints MAE, R2, and 3 sample predictions vs. their actual values, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact scikit-learn calls to use.
    - The FIRST time you run this, `fetch_california_housing()` downloads a
      small dataset file (a few MB) from the internet and caches it locally
      (usually under `~/scikit_learn_data/`) -- this needs an internet
      connection once; every run after that is fully offline. If the
      download fails (no internet, firewall), retry once you have a
      connection -- there is no offline fallback for this exercise, since
      scikit-learn ships no comparably-sized regression dataset locally.
    - `AssertionError` on the R2 check -> double-check `random_state=42` was
      passed to BOTH the subsample step and `train_test_split` -- a
      different subsample or split changes the score.
"""

import numpy as np
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score


def load_data(n_samples: int = 2000):
    """
    TODO 1: Load the California housing dataset, subsample it down to
    `n_samples` rows, and return `(X, y)`.

    Rules:
      - `data = fetch_california_housing()` gives you `data.data` (features,
        shape (20640, 8)) and `data.target` (labels, shape (20640,)).
      - Subsample with a SEEDED random choice, not a plain slice -- a plain
        `X[:2000]` would just take rows in file order, which may not be
        representative. Use:
            rng = np.random.RandomState(42)
            idx = rng.choice(len(data.data), size=n_samples, replace=False)
      - Return `(data.data[idx], data.target[idx])`.

    Hints:
      - `replace=False` means no row is picked twice -- required for a valid
        random sample of distinct rows.
    """
    raise NotImplementedError(
        "TODO 1: implement load_data using fetch_california_housing() + a seeded subsample"
    )


def split_data(X, y):
    """
    TODO 2: Split `X`/`y` into training and test sets, and return
    `(X_train, X_test, y_train, y_test)`.

    Rules:
      - Same pattern as Exercise 1:
        `train_test_split(X, y, test_size=0.2, random_state=42)`.

    Hints:
      - Return `train_test_split(...)`'s result directly.
    """
    raise NotImplementedError(
        "TODO 2: implement split_data using train_test_split(..., test_size=0.2, random_state=42)"
    )


def train_model(X_train, y_train):
    """
    TODO 3: Create and train a `LinearRegression` model, and return it.

    Rules:
      - `LinearRegression()` has no `random_state` -- fitting a linear
        regression is a deterministic calculation (there's a closed-form
        solution), not a randomized search, so there's nothing to seed.
      - `.fit(X_train, y_train)`, then return the model.

    Hints:
      - `model = LinearRegression(); model.fit(X_train, y_train); return model`
    """
    raise NotImplementedError("TODO 3: implement train_model using LinearRegression")


def evaluate(model, X_test, y_test):
    """
    TODO 4: Predict on `X_test` and return `(mae, r2, predictions)`.

    Rules:
      - `predictions = model.predict(X_test)`.
      - `mae = mean_absolute_error(y_test, predictions)`.
      - `r2 = r2_score(y_test, predictions)`.
      - Return all three -- `predictions` is reused below to print sample
        predictions vs. actual values, so don't call `.predict` a second
        time for that.

    Hints:
      - `return mae, r2, predictions`
    """
    raise NotImplementedError("TODO 4: implement evaluate using mean_absolute_error + r2_score")


if __name__ == "__main__":
    print("=== Regression self-check: California housing + LinearRegression ===\n")

    X, y = load_data()
    print(f"OK loaded + subsampled California housing: {X.shape[0]} rows, "
          f"{X.shape[1]} features")

    X_train, X_test, y_train, y_test = split_data(X, y)
    print(f"OK split into {len(X_train)} training rows / {len(X_test)} test rows")

    model = train_model(X_train, y_train)
    print("OK trained LinearRegression")

    mae, r2, predictions = evaluate(model, X_test, y_test)
    print(f"MAE: {mae:.3f} (in units of $100,000s -- e.g. 0.5 means off by ~$50,000 on average)")
    print(f"R-squared: {r2:.3f}")

    print("\n3 sample predictions vs. actual (units of $100,000s):")
    for i in range(3):
        print(f"  predicted={predictions[i]:.2f}  actual={y_test[i]:.2f}")

    assert r2 > 0.5, f"Expected R-squared > 0.5, got {r2:.3f}"
    print("\nOK R-squared is above 0.5")

    print("\nAll checks passed!")
