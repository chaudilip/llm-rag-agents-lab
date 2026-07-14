"""
Exercise 3: The accuracy trap — imbalanced classification metrics
==================================================================

What this teaches:
    LESSON.md section 4's "accuracy trap," reproduced with your own hands
    instead of taken on faith: on IMBALANCED data (one class much rarer than
    the other), a model that predicts the majority class for every single
    row can score a deceptively high accuracy while being completely useless
    at the thing that actually matters -- catching the rare class.

    You'll build a synthetic imbalanced dataset (90% majority class, 10%
    minority class -- think "fraud" vs. "not fraud"), compute the accuracy of
    a baseline that always guesses the majority class, then train a real
    LogisticRegression model and compare precision/recall side by side. The
    asserts at the bottom don't just check "your code works" -- they check
    that you've reproduced the trap: baseline accuracy looks fine, baseline
    recall is zero, and the real model's accuracy barely improves even though
    its recall is dramatically better.

How to run it:
    python phase-03-ml-fundamentals/exercises/03_classification_metrics.py

What success looks like:
    Prints baseline and model metrics side by side, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact scikit-learn calls to use.
    - `AssertionError` on a metric check -> double-check `random_state=42` was
      passed everywhere the docstrings specify it (`make_classification`,
      `train_test_split`, `LogisticRegression`) -- any one of these being
      unseeded changes every downstream number.
"""

import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score


def load_data():
    """
    TODO 1: Generate a synthetic imbalanced binary classification dataset,
    and return `(X, y)`.

    Rules:
      - `make_classification(n_samples=1000, n_features=10, n_informative=5,
        weights=[0.9, 0.1], random_state=42)`.
      - `weights=[0.9, 0.1]` is what makes this imbalanced: ~90% of rows get
        label 0 (the majority class), ~10% get label 1 (the minority class --
        the "interesting" one you'd actually want to catch, like fraud).
      - Return `(X, y)` directly from `make_classification`'s result (it
        already returns exactly that 2-tuple).

    Hints:
      - `return make_classification(n_samples=1000, n_features=10,
        n_informative=5, weights=[0.9, 0.1], random_state=42)`
    """
    raise NotImplementedError("TODO 1: implement load_data using make_classification with weights=[0.9, 0.1]")


def split_data(X, y):
    """
    TODO 2: Split `X`/`y` into training and test sets, and return
    `(X_train, X_test, y_train, y_test)`.

    Rules:
      - `train_test_split(X, y, test_size=0.2, random_state=42,
        stratify=y)`.
      - `stratify=y` is new here and matters for imbalanced data: it forces
        the train and test splits to each keep roughly the SAME 90/10 class
        ratio as the full dataset. Without it, an unlucky random split could
        put almost none of the rare class in the test set at all, making the
        metrics below meaningless.

    Hints:
      - Return `train_test_split(...)`'s result directly.
    """
    raise NotImplementedError(
        "TODO 2: implement split_data using train_test_split(..., test_size=0.2, random_state=42, stratify=y)"
    )


def baseline_predict(y_test):
    """
    TODO 3: Build the "always guess the majority class" baseline: an array
    the same length as `y_test`, where every value is `0` (the majority
    class label from `load_data`'s `weights=[0.9, 0.1]`).

    Rules:
      - This baseline never looks at `X_test` at all -- that's the whole
        point. It's the simplest possible "model": predict the same answer
        no matter what the input is.
      - `np.zeros_like(y_test)` creates an array of zeros with the same
        shape and dtype as `y_test`.

    Hints:
      - `return np.zeros_like(y_test)`
    """
    raise NotImplementedError("TODO 3: implement baseline_predict using np.zeros_like")


def train_model(X_train, y_train):
    """
    TODO 4: Create and train a `LogisticRegression` model, and return it.

    Rules:
      - `LogisticRegression(random_state=42, max_iter=1000)` -- logistic
        regression despite the name is a CLASSIFICATION algorithm (predicts a
        category, here 0 or 1), not a regression one; `max_iter=1000` gives
        its internal optimizer enough iterations to converge on this dataset
        (the default of 100 sometimes isn't enough and prints a warning).
      - `.fit(X_train, y_train)`, then return the model.

    Hints:
      - `model = LogisticRegression(random_state=42, max_iter=1000);
        model.fit(X_train, y_train); return model`
    """
    raise NotImplementedError("TODO 4: implement train_model using LogisticRegression")


def compute_metrics(y_true, y_pred):
    """
    TODO 5: Compute and return `(accuracy, precision, recall)` for a set of
    predictions against the true labels.

    Rules:
      - `accuracy = accuracy_score(y_true, y_pred)`.
      - `precision = precision_score(y_true, y_pred, zero_division=0)`.
      - `recall = recall_score(y_true, y_pred, zero_division=0)`.
      - `zero_division=0` matters for the baseline: if a set of predictions
        contains NO positive (class-1) predictions at all, precision's math
        divides by zero -- `zero_division=0` tells scikit-learn to report
        `0.0` in that case instead of raising or warning.

    Hints:
      - `return accuracy, precision, recall`
    """
    raise NotImplementedError(
        "TODO 5: implement compute_metrics using accuracy_score, precision_score, recall_score"
    )


if __name__ == "__main__":
    print("=== Classification metrics self-check: the accuracy trap ===\n")

    X, y = load_data()
    print(f"OK generated {len(X)} rows, class counts: {np.bincount(y)}")

    X_train, X_test, y_train, y_test = split_data(X, y)
    print(f"OK split into {len(X_train)} training rows / {len(X_test)} test rows "
          f"(test class counts: {np.bincount(y_test)})")

    baseline_preds = baseline_predict(y_test)
    baseline_acc, baseline_prec, baseline_rec = compute_metrics(y_test, baseline_preds)
    print(f"\nBaseline (always predict majority class):"
          f"\n  accuracy={baseline_acc:.3f}  precision={baseline_prec:.3f}  recall={baseline_rec:.3f}")

    model = train_model(X_train, y_train)
    model_preds = model.predict(X_test)
    model_acc, model_prec, model_rec = compute_metrics(y_test, model_preds)
    print(f"\nLogisticRegression:"
          f"\n  accuracy={model_acc:.3f}  precision={model_prec:.3f}  recall={model_rec:.3f}")

    assert baseline_acc > 0.85, f"Expected baseline accuracy > 0.85, got {baseline_acc:.3f}"
    print("\nOK baseline accuracy looks deceptively good (>0.85)")

    assert baseline_rec == 0.0, f"Expected baseline recall == 0.0, got {baseline_rec:.3f}"
    print("OK baseline recall is exactly 0.0 -- it never catches the minority class")

    assert model_rec > baseline_rec, (
        f"Expected the model's recall ({model_rec:.3f}) to beat the baseline's ({baseline_rec:.3f})"
    )
    print(f"OK the real model's recall ({model_rec:.3f}) beats the baseline's ({baseline_rec:.3f})")

    assert model_acc - baseline_acc < 0.05, (
        f"Expected accuracy to barely move ({model_acc:.3f} vs {baseline_acc:.3f}) despite "
        f"the huge recall difference -- that's the whole point of the accuracy trap"
    )
    print("OK accuracy barely improved despite the huge recall difference -- that's the accuracy trap")

    print("\nAll checks passed!")
