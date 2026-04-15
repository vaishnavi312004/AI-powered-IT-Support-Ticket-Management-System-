from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report


def normalize_category(raw: str) -> str:
    val = raw.lower()
    if "hardware" in val or "device" in val:
        return "Hardware"
    if "network" in val or "connectivity" in val:
        return "Network"
    if "hr" in val or "human" in val:
        return "HR"
    if "software" in val or "application" in val:
        return "Software"
    if "security" in val:
        return "Security"
    return "Specialized"


def clean_csv(path: Path) -> pd.DataFrame:
    lines = path.read_text(encoding="utf-8").splitlines()
    lines = [line for line in lines if not line.startswith("<<<<<<<") and not line.startswith(">>>>>>>") and not line.startswith("=======")]
    temp = path.parent / "_cleaned_dataset.csv"
    temp.write_text("\n".join(lines), encoding="utf-8")
    df = pd.read_csv(temp)
    temp.unlink(missing_ok=True)
    return df


def main():
    root = Path(__file__).resolve().parents[1]
    dataset = root / "industrial_support_ticket_dataset.csv"
    out_dir = root / "backend" / "app" / "ai" / "models"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = clean_csv(dataset)
    df = df.dropna(subset=["text", "category"])
    #df["category"] = df["category"].map(normalize_category)

    
    x_train, x_test, y_train, y_test = train_test_split(
    df["text"],
    df["category"],   # ✅ USE CATEGORY
    test_size=0.2,
    random_state=42,
    )


    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ("clf", LogisticRegression(max_iter=300, multi_class="auto")),
        ]
    )

    pipeline.fit(x_train, y_train)
    preds = pipeline.predict(x_test)

    print(classification_report(y_test, preds))

    vectorizer = pipeline.named_steps["tfidf"]
    model = pipeline.named_steps["clf"]

    x_all = vectorizer.fit_transform(df["text"])
    model.fit(x_all, df["category"])

    joblib.dump(vectorizer, out_dir / "tfidf_vectorizer.joblib")
    joblib.dump(model, out_dir / "category_model.joblib")
    print("Saved model artifacts to", out_dir)


if __name__ == "__main__":
    main()
