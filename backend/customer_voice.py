
import pandas as pd
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_FILE = os.path.join(BASE_DIR, "data", "customer_reviews.csv")
CLEAN_FILE = os.path.join(BASE_DIR, "data", "customer_reviews_clean.csv")
SENTIMENT_FILE = os.path.join(BASE_DIR, "data", "customer_reviews_sentiment.csv")


def clean_customer_reviews():

    print("\nCUSTOMER VOICE - DATA CLEANING")
    print("--------------------------------")

    df = pd.read_csv(RAW_FILE)
    df.columns = df.columns.str.strip()

    df["Review Text"] = df["Review Text"].astype("string").str.strip()
    df["Review Date"] = pd.to_datetime(df["Review Date"], errors="coerce")
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

    df = df.dropna(subset=["Review Date", "Review Text", "Rating"])
    df = df[df["Rating"].between(1, 5)]
    df = df[df["Review Text"].str.strip() != ""]

    df = df.drop_duplicates(
        subset=["Review Date", "Review Text", "Rating"]
    )

    df = df.reset_index(drop=True)
    df.to_csv(CLEAN_FILE, index=False)

    print("Original records:", 1216)
    print("Cleaned records:", len(df))
    print("Removed records:", 1216 - len(df))
    print("Saved:", CLEAN_FILE)

    return df


def analyze_customer_sentiment():

    print("\nCUSTOMER SENTIMENT ANALYSIS")
    print("--------------------------------")

    # Load cleaned reviews
    df = pd.read_csv(CLEAN_FILE)

    # Initialize VADER analyzer
    analyzer = SentimentIntensityAnalyzer()

    # Calculate sentiment scores
    df["Sentiment Score"] = df["Review Text"].apply(
        lambda text: analyzer.polarity_scores(str(text))["compound"]
    )

    # Classify sentiment
    def classify_sentiment(score):

        if score >= 0.05:
            return "Positive"

        elif score <= -0.05:
            return "Negative"

        else:
            return "Neutral"

    df["Sentiment"] = df["Sentiment Score"].apply(
        classify_sentiment
    )

    # Save sentiment results
    df.to_csv(SENTIMENT_FILE, index=False)

    # Display results
    print("Total reviews analyzed:", len(df))

    print("\nSentiment Distribution:")
    print(df["Sentiment"].value_counts())

    print("\nAverage Sentiment Score:")
    print(round(df["Sentiment Score"].mean(), 3))

    print("\nRating and Sentiment Comparison:")
    print(pd.crosstab(df["Rating"], df["Sentiment"]))

    print("\nSentiment analysis saved to:")
    print(SENTIMENT_FILE)

    return df


if __name__ == "__main__":

    clean_customer_reviews()
    analyze_customer_sentiment()
