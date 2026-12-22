import hashlib
import re
import pandas as pd


def scrub_pii(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[REDACTED_EMAIL]", str(text))
    return re.sub(r"\b\+?\d[\d\s-]{7,}\b", "[REDACTED_PHONE]", text)


def hash_id(val: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{str(val).strip().lower()}".encode()).hexdigest()[:16]


def clean_beauty_reviews(df: pd.DataFrame, salt: str) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["review_text", "product_id"]).copy()
    df["anon_user_id"] = df["reviewer_id"].apply(lambda x: hash_id(x, salt))
    df["clean_text"] = df["review_text"].fillna("").apply(scrub_pii)
    df["skin_type"] = df["skin_type"].fillna("Unknown").str.strip().str.title()
    q1, q3 = df["price_usd"].quantile([0.25, 0.75])
    iqr = q3 - q1
    df["is_price_outlier"] = (df["price_usd"] > q3 + 1.5 * iqr).astype(int)
    df["rating_num"] = pd.to_numeric(df["rating"], errors="coerce").clip(1, 5)
    return df.drop(columns=["reviewer_id"])
