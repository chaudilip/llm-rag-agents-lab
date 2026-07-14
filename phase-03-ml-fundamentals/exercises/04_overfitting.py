"""
Exercise 4: Overfitting — a decision tree depth sweep
==================================================================

What this teaches:
    LESSON.md section 5's bias-variance intuition, made visible as two
    numbers you compute yourself: train a `DecisionTreeClassifier` at every
    `max_depth` from 1 to 15 on the SAME train/test split, and record both
    train accuracy and test accuracy at each depth. Plotted side by side (or
    just read as a table), the two curves tell the whole story:

    - At low depth, BOTH train and test accuracy are low -- the tree is too
      simple to capture the pattern (underfitting, high bias).
    - As depth increases, train accuracy climbs toward 1.0 (perfect) while
      test accuracy climbs too, for a while.
    - Past some depth, train accuracy keeps climbing (the tree is now
      complex enough to memorize individual training rows, including their
      noise) while test accuracy flattens or gets WORSE -- that gap between
      the two curves is overfitting (high variance), directly visible as a
      gap between two lines instead of an abstract idea.

    Dataset: a synthetic classification dataset with `flip_y=0.1` (10% of
    labels are deliberately randomized) -- real noise a shallow tree can't
    fit, but a deep enough tree can memorize anyway. Iris (Exercise 1) is
    too easy and clean to show this effect; this dataset is built
    specifically to make overfitting visible.

How to run it:
    python phase-03-ml-fundamentals/exercises/04_overfitting.py

What success looks like:
    Prints a depth-by-depth table of train vs. test accuracy, then the best
    depth by test accuracy, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact scikit-learn calls to use.
    - `AssertionError` on the final check -> double-check `random_state=42`
      was passed to `make_classification`, `train_test_split`, AND every
      `DecisionTreeClassifier` in the sweep -- an unseeded tree can pick
      different (equally valid) splits when features tie, changing the
      exact accuracy numbers.
"""

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

MAX_DEPTH_TO_TRY = 15


def load_data():
    """
    TODO 1: Generate a synthetic classification dataset with realistic
    label noise, and return `(X, y)`.

    Rules:
      - `make_classification(n_samples=300, n_features=20, n_informative=5,
        n_redundant=5, flip_y=0.1, random_state=42)`.
      - `flip_y=0.1` randomly flips 10% of labels after generation -- this is
        what makes a very deep tree's "perfect" training fit meaningless: it's
        partly memorizing labels that are just noise.
      - Return `(X, y)` directly.

    Hints:
      - `return make_classification(n_samples=300, n_features=20,
        n_informative=5, n_redundant=5, flip_y=0.1, random_state=42)`
    """
    raise NotImplementedError(
        "TODO 1: implement load_data using make_classification with flip_y=0.1"
    )


def split_data(X, y):
    """
    TODO 2: Split `X`/`y` into training and test sets, and return
    `(X_train, X_test, y_train, y_test)`.

    Rules:
      - `train_test_split(X, y, test_size=0.3, random_state=42)` -- 30% held
        out this time (rather than Exercise 1/2's 20%) since this dataset only
        has 300 rows total; a larger test fraction keeps the test accuracy
        numbers from being too noisy with so few rows.

    Hints:
      - Return `train_test_split(...)`'s result directly.
    """
    raise NotImplementedError(
        "TODO 2: implement split_data using train_test_split(..., test_size=0.3, random_state=42)"
    )


def depth_sweep(X_train, y_train, X_test, y_test):
    """
    TODO 3: For every depth from 1 to `MAX_DEPTH_TO_TRY` (15) inclusive,
    train a `DecisionTreeClassifier(max_depth=depth, random_state=42)` on
    the training set, and record BOTH its training accuracy and its test
    accuracy. Return `(train_accs, test_accs)` -- two lists of 15 floats
    each, in depth order (`train_accs[0]` is depth 1, `train_accs[14]` is
    depth 15).

    Rules:
      - Loop `for depth in range(1, MAX_DEPTH_TO_TRY + 1):`.
      - Each iteration: create a NEW `DecisionTreeClassifier(max_depth=depth,
        random_state=42)`, fit it on `(X_train, y_train)`.
      - Training accuracy: predict on `X_train`, score against `y_train`.
      - Test accuracy: predict on `X_test`, score against `y_test`.
      - Append each depth's train accuracy and test accuracy to their
        respective lists.

    Hints:
      - `accuracy_score(y_train, model.predict(X_train))` and
        `accuracy_score(y_test, model.predict(X_test))`.
    """
    raise NotImplementedError(
        "TODO 3: implement depth_sweep, looping max_depth from 1 to 15 and recording both accuracies"
    )


def find_best_depth(test_accs):
    """
    TODO 4: Given the list of 15 test accuracies from `depth_sweep` (index 0
    = depth 1, ... index 14 = depth 15), return the DEPTH (an int from 1 to
    15, not the list index) that achieved the highest test accuracy.

    Rules:
      - If there's a tie, returning the FIRST (shallowest) depth that hits
        the maximum is the right choice -- a shallower tree that ties on
        test accuracy is strictly preferable (simpler, less likely to be
        overfit by chance), so don't just take the last match.
      - Remember the depth is the list index PLUS ONE (`test_accs[0]` is
        depth 1).

    Hints:
      - `best_index = test_accs.index(max(test_accs))` finds the first
        occurrence of the maximum value; `.index()` always returns the
        first match, which is exactly the tie-breaking rule above.
      - `return best_index + 1`
    """
    raise NotImplementedError("TODO 4: implement find_best_depth using max()/.index()")


if __name__ == "__main__":
    print("=== Overfitting self-check: decision tree depth sweep ===\n")

    X, y = load_data()
    print(f"OK generated {len(X)} rows, {X.shape[1]} features (10% label noise)")

    X_train, X_test, y_train, y_test = split_data(X, y)
    print(f"OK split into {len(X_train)} training rows / {len(X_test)} test rows\n")

    train_accs, test_accs = depth_sweep(X_train, y_train, X_test, y_test)
    assert len(train_accs) == MAX_DEPTH_TO_TRY, f"Expected {MAX_DEPTH_TO_TRY} train accuracies, got {len(train_accs)}"
    assert len(test_accs) == MAX_DEPTH_TO_TRY, f"Expected {MAX_DEPTH_TO_TRY} test accuracies, got {len(test_accs)}"

    print(f"{'depth':>5}  {'train_acc':>9}  {'test_acc':>8}")
    for depth in range(1, MAX_DEPTH_TO_TRY + 1):
        i = depth - 1
        print(f"{depth:5d}  {train_accs[i]:9.3f}  {test_accs[i]:8.3f}")

    best_depth = find_best_depth(test_accs)
    print(f"\nBest depth by test accuracy: {best_depth} "
          f"(test_acc={test_accs[best_depth - 1]:.3f})")

    assert train_accs[14] > test_accs[14], (
        f"Expected train accuracy at depth 15 ({train_accs[14]:.3f}) to exceed test "
        f"accuracy at depth 15 ({test_accs[14]:.3f}) -- that gap IS overfitting"
    )
    print(f"OK at depth 15, train_acc ({train_accs[14]:.3f}) > test_acc ({test_accs[14]:.3f}) -- overfitting confirmed")

    print("\nAll checks passed!")
