import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from api import emotion, intents

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)


def report(title, mod, predict_fn):
    X, y = mod.X, mod.y
    labels = sorted(set(y))
    print("=" * 70)
    print(title)
    print("=" * 70)
    print(f"Training sentences: {len(X)}, labels: {len(labels)}")

    # 1) Cross-validation (5-fold): model ko aise jumle jo us ne training mein nahi dekhe
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    pred = cross_val_predict(mod._build(), X, y, cv=cv)
    acc = (pd.Series(pred) == pd.Series(y)).mean()
    print(f"\n[5-fold cross-validation] accuracy: {acc:.2f}")
    print(classification_report(y, pred, labels=labels, digits=2, zero_division=0))
    print("Confusion matrix (rows = true label, columns = predicted):")
    cm = confusion_matrix(y, pred, labels=labels)
    print(pd.DataFrame(cm, index=labels, columns=labels))

    # 2) Held-out test (mere likhe hue alag jumle)
    true = [want for _, want in mod.TEST]
    got = [predict_fn(text) for text, _ in mod.TEST]
    right = sum(1 for a, b in zip(true, got) if a == b)
    print(f"\n[Held-out test] {right}/{len(true)} correct ({right / len(true):.2f})")
    print(classification_report(true, got, labels=labels, digits=2, zero_division=0))
    for (text, want), g in zip(mod.TEST, got):
        if g != want:
            print(f"  WRONG: '{text}' -> {g}, correct was: {want}")
    print()


def main():
    report("INTENT MODEL (Ask)", intents,
           lambda t: intents.predict_intent(intents.clean(t))[0])
    report("EMOTION MODEL (Mind Check)", emotion,
           lambda t: emotion.predict_emotion(t)[0])


if __name__ == "__main__":
    main()