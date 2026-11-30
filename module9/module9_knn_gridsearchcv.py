"""Module 9: k-NN classification with NumPy and GridSearchCV.

AI Assistance Disclosure:
This program was prepared with the assistance of an AI tool (ChatGPT).
AI was used to help draft and review the code.

Reference: https://scikit-learn.org/stable/modules/generated/
sklearn.model_selection.GridSearchCV.html
"""

import numpy as np
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GridSearchCV, KFold, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier


def read_integer(prompt, minimum):
    while True:
        try:
            value = int(input(prompt))
            if minimum <= value <= np.iinfo(np.int64).max:
                return value
        except ValueError:
            pass
        print(f"Error: enter an integer from {minimum} to {np.iinfo(np.int64).max}.")


def read_real(prompt):
    while True:
        try:
            value = float(input(prompt))
            if np.isfinite(value):
                return value
        except ValueError:
            pass
        print("Error: enter a finite real number.")


def read_pairs(size, name):
    # Separate arrays preserve floating-point features and integer labels.
    features = np.empty((size, 1), dtype=float)
    labels = np.empty(size, dtype=np.int64)
    for i in range(size):
        print(f"{name} pair {i + 1} of {size}:")
        features[i, 0] = read_real("  Enter x (input feature): ")
        labels[i] = read_integer("  Enter y (non-negative class label): ", 0)
    return features, labels


def select_model(features, labels):
    """Choose k using only TrainS, then refit on all of TrainS."""
    n = len(labels)
    if n == 1:
        print("Note: N = 1 cannot support cross-validation; only k = 1 is valid.")
        return KNeighborsClassifier(n_neighbors=1).fit(features, labels), 1

    _, counts = np.unique(labels, return_counts=True)
    if counts.min() >= 2:
        cv = StratifiedKFold(n_splits=min(5, int(counts.min())),
                            shuffle=True, random_state=42)
    else:
        # Stratification cannot put a singleton class in every validation fold.
        print("Note: a class has only one example; using shuffled KFold.")
        cv = KFold(n_splits=min(5, n), shuffle=True, random_state=42)

    splits = list(cv.split(features, labels))
    # k must not exceed the training subset size in ANY CV fold.
    max_k = min(10, min(len(train) for train, _ in splits))
    candidates = np.arange(1, max_k + 1)
    print(f"Searching k = 1 through {max_k} using {len(splits)} CV folds.")
    search = GridSearchCV(
        KNeighborsClassifier(),
        param_grid={"n_neighbors": candidates},
        scoring="accuracy", cv=splits, refit=True, error_score="raise"
    )
    search.fit(features, labels)
    # With ascending candidates, equal best scores select the smaller k.
    return search.best_estimator_, int(search.best_params_["n_neighbors"])


def main():
    n = read_integer("Enter N (number of training pairs): ", 1)
    x_train, y_train = read_pairs(n, "Training")
    m = read_integer("Enter M (number of test pairs): ", 1)
    x_test, y_test = read_pairs(m, "Test")

    model, best_k = select_model(x_train, y_train)
    # TestS is used only after k selection; it never enters GridSearchCV.fit.
    predictions = model.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    print(f"Best k: {best_k}")
    print(f"Test accuracy: {accuracy:.4f} ({accuracy:.2%})")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled; no result calculated.")
