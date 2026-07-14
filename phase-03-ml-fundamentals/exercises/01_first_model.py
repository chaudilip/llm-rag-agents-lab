"""
Exercise 1: Your first model — Iris + K-Nearest Neighbors
==================================================================

What this teaches:
    The full fit/predict loop from LESSON.md section 1 and 2, end to end, on
    the smallest real dataset scikit-learn ships: the Iris flower dataset (150
    flowers, 4 measurements each -- sepal/petal length and width -- 3 species
    labels). You'll split the data, train a KNeighborsClassifier (KNN,
    K-Nearest Neighbors: it predicts a new flower's species by looking at its
    `K` closest neighbors in the training data and taking a majority vote),
    and measure accuracy on data the model never trained on.

    This is the "hello world" of ML (Machine Learning) -- every later
    exercise and the mini-project reuse this exact shape: load data, split,
    fit, predict, evaluate.

How to run it:
    python phase-03-ml-fundamentals/exercises/01_first_model.py

What success looks like:
    Prints the train/test split sizes and the test accuracy, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact scikit-learn calls to use.
    - `ModuleNotFoundError: No module named 'sklearn'` -> run
      `pip install -r phase-03-ml-fundamentals/requirements.txt` first.
    - `AssertionError` on the accuracy check -> double-check you passed
      `random_state=42` to `train_test_split` (a different split can change
      the score slightly) and that you're evaluating on `X_test`/`y_test`,
      never on the training data.
"""

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score


def load_data():
    """
    TODO 1: Load the Iris dataset and return `(X, y)`.

    Rules:
      - `load_iris()` returns a "Bunch" (a dict-like object) with `.data`
        (the features, a 2D array of shape (150, 4)) and `.target` (the
        labels, a 1D array of shape (150,) with values 0/1/2 for the three
        species).
      - Return `(iris.data, iris.target)`.

    Hints:
      - `iris = load_iris(); return iris.data, iris.target`
    """
    raise NotImplementedError("TODO 1: implement load_data using load_iris()")


def split_data(X, y):
    """
    TODO 2: Split `X`/`y` into training and test sets, and return
    `(X_train, X_test, y_train, y_test)` in that order.

    Rules:
      - Use `train_test_split(X, y, test_size=0.2, random_state=42)` --
        20% of the rows held out for testing, and a fixed `random_state` so
        the split (and therefore the final accuracy) is identical every time
        this file runs, on any machine.
      - Do NOT touch the model in this function -- splitting happens before
        training ever starts (LESSON.md section 2, "the golden rule").

    Hints:
      - `train_test_split` already returns exactly the 4-tuple in the order
        this function needs -- just return its result directly.
    """
    raise NotImplementedError(
        "TODO 2: implement split_data using train_test_split(..., test_size=0.2, random_state=42)"
    )


def train_model(X_train, y_train):
    """
    TODO 3: Create and train a KNeighborsClassifier, and return the fitted
    model.

    Rules:
      - `KNeighborsClassifier(n_neighbors=5)` -- classify a new point by
        majority vote among its 5 nearest neighbors in the training data.
      - Call `.fit(X_train, y_train)` on it, then return the model object
        (fit modifies the model in place AND returns it, so
        `return KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)`
        works in one line).

    Hints:
      - `model = KNeighborsClassifier(n_neighbors=5); model.fit(X_train,
        y_train); return model`
    """
    raise NotImplementedError("TODO 3: implement train_model using KNeighborsClassifier(n_neighbors=5)")


def evaluate(model, X_test, y_test):
    """
    TODO 4: Predict labels for `X_test` and return the accuracy against the
    true `y_test` labels, as a float between 0 and 1.

    Rules:
      - `predictions = model.predict(X_test)` -- never call `.predict` on
        `X_train` here; that would be measuring memorization, not learning
        (LESSON.md section 2).
      - `return accuracy_score(y_test, predictions)`.

    Hints:
      - `accuracy_score(y_true, y_pred)` returns the fraction of predictions
        that exactly matched the true label.
    """
    raise NotImplementedError("TODO 4: implement evaluate using model.predict + accuracy_score")


if __name__ == "__main__":
    print("=== First model self-check: Iris + KNeighborsClassifier ===\n")

    X, y = load_data()
    print(f"OK loaded Iris: {X.shape[0]} flowers, {X.shape[1]} features, "
          f"{len(set(y))} species")

    X_train, X_test, y_train, y_test = split_data(X, y)
    print(f"OK split into {len(X_train)} training rows / {len(X_test)} test rows")

    model = train_model(X_train, y_train)
    print("OK trained KNeighborsClassifier(n_neighbors=5)")

    accuracy = evaluate(model, X_test, y_test)
    print(f"Test accuracy: {accuracy:.3f}")

    assert accuracy > 0.9, f"Expected test accuracy > 0.9, got {accuracy:.3f}"
    print("OK test accuracy is above 0.9")

    print("\nAll checks passed!")
