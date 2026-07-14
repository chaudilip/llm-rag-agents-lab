# Phase 03 — ML Fundamentals

**Prerequisites:** Phase 02 (Data Engineering) · **Est. effort:** 3-4 sessions (~2-3 hours each)

## What you'll learn

- What "learning" actually means for a model: features (inputs) and labels
  (correct answers), and the `fit`/`predict` pattern every ML (Machine Learning)
  library shares.
- The golden rule of ML: never evaluate a model on the data it trained on — the
  train/test split, and why skipping it lies to you about how good your model is.
- The two basic problem shapes: regression (predicting a number) vs. classification
  (predicting a category).
- Why "accuracy" alone is a trap on imbalanced data, and the metrics that don't lie:
  precision, recall, F1 score, MAE (Mean Absolute Error), R-squared, and how to read
  a confusion matrix.
- Overfitting vs. underfitting, and the bias-variance intuition that explains both.
- The scikit-learn "recipe" — the same five lines of code for almost every model —
  so trying a new algorithm is cheap.

## 1. What "learning" means

A **model** is a function tuned from examples, not a set of rules you wrote by
hand. Contrast this with the code you've written so far: an `if age > 18` check is
a rule *you* decided on. A model, instead, is shown many examples and adjusts its
own internal numbers until its predictions match the examples well — you never
write the rule "if these five things are true, predict spam"; the model works
that out itself from data.

Every ML problem is built from the same two pieces:

- **Features (`X`)** — the inputs the model looks at, one column per measurable
  thing (a flower's petal length, a house's square footage, a customer's age).
  Think of a row of features the same way you'd think of a JSON (JavaScript
  Object Notation) object being sent to an API (Application Programming
  Interface) endpoint — a fixed set of named fields describing one example.
- **Labels (`y`)** — the correct answer for each row, the thing you're trying to
  predict (a flower's species, a house's price, whether a transaction is fraud).
  Labels exist in your training and test data; in the real world, at prediction
  time, you only have `X` and you're asking the model to guess `y`.

scikit-learn — the library this whole phase uses — represents almost every model
the same way, no matter the algorithm:

```python
model.fit(X_train, y_train)      # learn from examples
predictions = model.predict(X_test)  # guess labels for new, unseen rows
```

`fit` is training: the model looks at `X_train` and `y_train` together and adjusts
itself. `predict` is inference: given only `X_test` (no labels), the model
outputs its best guess. That's it — that's the entire mental model for this
phase. Every algorithm you'll meet (K-Nearest Neighbors — commonly abbreviated
KNN, linear regression, decision trees, and later, neural networks) fits into
this same two-method shape.

## 2. The golden rule: train/test split

If you train a model on some data and then check its accuracy on that *same*
data, you're not measuring whether it learned anything — you're measuring how
well it memorized. A model that has literally seen every answer during training
can score 100% on that data while being useless on anything new, the same way a
student who saw the exact exam questions and answers beforehand would "ace" a
test without having learned the subject.

The fix is the single most important habit in ML: **split your data before you
touch a model.**

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```

- `test_size=0.2` holds back 20% of the rows — the model never sees them during
  `fit`.
- `random_state=42` fixes the random shuffle so the split is identical every time
  you run the code — the ML equivalent of seeding a random number generator so a
  test is reproducible instead of flaky.

You train on `X_train`/`y_train` and only ever evaluate on `X_test`/`y_test`.
Evaluating on training data is the single most common mistake beginners make, and
it always makes a model look better than it is — a false positive as expensive as
a passing test suite that never actually ran your code.

## 3. Two problem shapes: regression vs. classification

Almost every supervised ML problem (supervised meaning: you have labeled
examples to learn from) is one of two shapes:

- **Regression** — the label is a number: a house price, a temperature, a
  delivery time. You're predicting "how much" or "how many."
- **Classification** — the label is a category from a fixed set: spam vs. not
  spam, three species of flower, fraud vs. not fraud. You're predicting "which
  one."

The shape of your problem decides which algorithms and which metrics apply.
`LinearRegression` doesn't make sense for "which species is this?" and
`accuracy` doesn't make sense for "what will this house sell for?" — knowing
which shape you're in is the first decision in every ML project, before you pick
a model.

## 4. Metrics that matter

**Accuracy** (percent of predictions that were correct) is the obvious metric to
reach for, and on balanced data it's fine. On **imbalanced data** — where one
category is rare — it's actively misleading. Imagine a fraud dataset where 99%
of transactions are legitimate: a model that predicts "not fraud" for
*everything*, never once looking at the input, scores 99% accuracy while being
completely useless — it catches zero fraud. This is the **accuracy trap**, and
Exercise 3 makes you reproduce it yourself so it's never abstract again.

The metrics that don't get fooled this way:

- **Precision** — of everything the model predicted as the positive class (e.g.
  "fraud"), what fraction actually was? High precision means few false alarms.
- **Recall** — of everything that actually *was* the positive class, what
  fraction did the model catch? High recall means few misses.
- **F1 score** — the harmonic mean of precision and recall, a single number that
  drops if either one is bad; useful when you want one number to compare models
  by, without picking a side between precision and recall.

There's an unavoidable trade-off between precision and recall (catch more fraud
and you'll also flag more false alarms) — which one matters more depends on the
cost of each kind of mistake, a business decision, not a math one.

A **confusion matrix** lays out every combination of predicted vs. actual class
in a grid — true positives, false positives, true negatives, false negatives —
so you can see exactly what kind of mistake a model makes, not just how often it
makes one. Reading one is a skill in itself: rows are usually the actual class,
columns the predicted class, and everything off the diagonal is an error.

For **regression**, "correct" doesn't exist the way it does for classification —
a predicted price of $301,000 against an actual $300,000 isn't "wrong," it's
close. Two metrics capture that:

- **MAE (Mean Absolute Error)** — the average size of your prediction errors, in
  the same units as the label (e.g. "off by $12,000 on average"). Easy to
  explain to a non-technical stakeholder.
- **R-squared** (the coefficient of determination, usually written **R²**) — a
  score from roughly 0 to 1 (it can go negative for a genuinely bad model)
  describing what fraction of the variation in the label your model explains.
  R² = 1 means perfect predictions; R² = 0 means your model does no better than
  always guessing the average; a negative R² means it does *worse* than that.

## 5. Overfitting and underfitting

- **Underfitting** — the model is too simple to capture the real pattern; it
  performs poorly on both training and test data. Like trying to fit a straight
  line through data that's clearly a curve.
- **Overfitting** — the model is complex enough to memorize the training data's
  noise, not just its pattern; it performs great on training data and poorly on
  test data. This is the failure mode the train/test split (section 2) exists to
  catch.

The intuition behind both is the **bias-variance trade-off**: a simple model has
high **bias** (strong, possibly wrong assumptions about the shape of the data —
underfitting) and low **variance** (it barely changes if you retrain on slightly
different data). A complex model has low bias but high **variance** (it changes a
lot depending on exactly which training rows it saw — overfitting, since it's
fitting noise specific to that particular sample). There's no free lunch:
increasing model complexity trades bias for variance, and the sweet spot in the
middle is what you're always hunting for. Exercise 4 makes you find that sweet
spot yourself, by literally sweeping a decision tree's depth from too-simple to
too-complex and watching both accuracy curves diverge.

## 6. The scikit-learn recipe

Every model in this phase — and most models you'll ever use in scikit-learn —
follows the exact same five-line recipe:

```python
from sklearn.something import SomeModel        # 1. import the model
model = SomeModel(random_state=42)             # 2. create it (with a fixed seed)
model.fit(X_train, y_train)                    # 3. train it
predictions = model.predict(X_test)            # 4. get predictions
score = some_metric(y_test, predictions)       # 5. evaluate it
```

This is deliberate design: because every model shares this interface, swapping
`KNeighborsClassifier` for `LogisticRegression` or `DecisionTreeClassifier` is a
one-line change, not a rewrite. That means the honest way to pick a model isn't
"guess which algorithm sounds best" — it's "try several, compare their scores on
the *same* held-out test set, and let the numbers decide." That habit — try
several, compare honestly — is what `PROJECT.md` asks you to do for real.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_first_model.py` — the Iris flower dataset (a classic ML starter dataset:
  150 flowers, 4 measurements each, 3 species) with `KNeighborsClassifier`
  (KNN, K-Nearest Neighbors — a classifier that predicts a point's label by
  majority vote among its `K` closest training points): split, fit, predict,
  accuracy.
- `02_regression.py` — California housing data (a built-in sklearn regression
  dataset) with `LinearRegression`: fit, MAE, R², and a look at real predictions
  vs. actual prices.
- `03_classification_metrics.py` — a synthetic imbalanced dataset; reproduce the
  accuracy trap yourself by comparing a "always guess majority class" baseline
  against a real model's precision and recall.
- `04_overfitting.py` — sweep a decision tree's max depth from 1 to 15, plot
  train vs. test accuracy, and find where it stops helping and starts hurting.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [StatQuest — Machine Learning Fundamentals: Bias and Variance](https://www.youtube.com/watch?v=EuBBz3bI-aA) —
  the clearest overfitting explanation on the internet; watch this before
  starting Exercise 4, not after.
- [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course) —
  free, interactive, the industry-standard intro; skim the sections on
  classification and regression to reinforce section 3 and 4 above.
- [scikit-learn — Getting Started](https://scikit-learn.org/stable/getting_started.html) —
  the exact five-line recipe from section 6, straight from the source; you'll
  reuse this pattern forever.

### Optional (go deeper)
- [StatQuest — Confusion Matrix](https://www.youtube.com/watch?v=Kdsp6soqA7o) —
  a deeper walkthrough of reading a confusion matrix, if section 4's summary
  wasn't enough.
- [Kaggle Learn — Intro to Machine Learning](https://www.kaggle.com/learn/intro-to-machine-learning) —
  free, hands-on, browser-based course covering the same fundamentals with a
  different dataset (also useful prep for `PROJECT.md`'s Titanic dataset).

## Done when…

- [ ] `python -m py_compile` succeeds on all four files in `exercises/`.
- [ ] All four exercises print `All checks passed!` when you run them.
- [ ] You can explain, in your own words, why evaluating a model on its own
      training data gives a falsely optimistic score.
- [ ] You can explain the accuracy trap: why a 99%-accurate model can still be
      useless, and which metrics (precision/recall) expose that.
- [ ] You can look at a train-accuracy-vs-test-accuracy curve (like Exercise 4
      produces) and point to where overfitting starts.
- [ ] `PROJECT.md`'s Titanic end-to-end project is done and meets its
      acceptance criteria, including no test-set leakage in preprocessing.
