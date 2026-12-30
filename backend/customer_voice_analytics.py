
import pandas as pd
import os
import re
from collections import Counter

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SENTIMENT_FILE = os.path.join(
    BASE_DIR, "data", "customer_reviews_sentiment.csv"
)


def get_customer_voice_analytics():

    # Load sentiment dataset
    df = pd.read_csv(SENTIMENT_FILE)

    # Convert date column
    df["Review Date"] = pd.to_datetime(
        df["Review Date"], errors="coerce"
    )

    # Basic KPIs
    total_reviews = len(df)
    average_rating = round(df["Rating"].mean(), 2)

    sentiment_counts = (
        df["Sentiment"]
        .value_counts()
        .reindex(["Positive", "Neutral", "Negative"], fill_value=0)
    )

    sentiment_percentages = (
        sentiment_counts / total_reviews * 100
    ).round(2)

    # Rating distribution
    rating_counts = (
        df["Rating"]
        .value_counts()
        .sort_index()
    )

    rating_labels = [
        f"{int(rating)} Star"
        for rating in rating_counts.index
    ]

    # Monthly review trends
    monthly_df = df.dropna(subset=["Review Date"]).copy()

    monthly_df["Month"] = (
        monthly_df["Review Date"].dt.to_period("M").astype(str)
    )

    monthly_reviews = (
        monthly_df.groupby("Month")
        .size()
        .sort_index()
    )

    monthly_sentiment = (
        monthly_df.groupby(["Month", "Sentiment"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["Positive", "Neutral", "Negative"], fill_value=0)
        .sort_index()
    )

    # Find common words in positive and negative reviews
    stop_words = {
        "the", "and", "was", "were", "is", "are", "a", "an",
        "to", "of", "in", "for", "it", "this", "that", "with",
        "on", "at", "we", "i", "our", "my", "very", "so",
        "they", "them", "their", "you", "your", "have", "has",
        "had", "be", "been", "as", "but", "not", "all", "from",
        "food", "place", "one", "there", "here", "me", "us"
    }

    def get_common_words(sentiment):

        reviews = df.loc[
            df["Sentiment"] == sentiment, "Review Text"
        ].dropna()

        words = []

        for review in reviews:
            tokens = re.findall(
                r"[a-zA-Z]{3,}", str(review).lower()
            )

            words.extend(
                word for word in tokens
                if word not in stop_words
            )

        return Counter(words).most_common(10)

    positive_words = get_common_words("Positive")
    negative_words = get_common_words("Negative")

    # Prepare result
    result = {
        "total_reviews": total_reviews,
        "average_rating": average_rating,

        "positive_count": int(sentiment_counts["Positive"]),
        "neutral_count": int(sentiment_counts["Neutral"]),
        "negative_count": int(sentiment_counts["Negative"]),

        "positive_percentage": float(sentiment_percentages["Positive"]),
        "neutral_percentage": float(sentiment_percentages["Neutral"]),
        "negative_percentage": float(sentiment_percentages["Negative"]),

        "rating_labels": rating_labels,
        "rating_values": rating_counts.astype(int).tolist(),

        "monthly_labels": monthly_reviews.index.tolist(),
        "monthly_values": monthly_reviews.astype(int).tolist(),

        "monthly_positive": monthly_sentiment["Positive"].astype(int).tolist(),
        "monthly_neutral": monthly_sentiment["Neutral"].astype(int).tolist(),
        "monthly_negative": monthly_sentiment["Negative"].astype(int).tolist(),

        "positive_words": positive_words,
        "negative_words": negative_words
    }

    return result


if __name__ == "__main__":

    analytics = get_customer_voice_analytics()

    print("\nCUSTOMER VOICE ANALYTICS")
    print("--------------------------------")

    print("Total Reviews:", analytics["total_reviews"])
    print("Average Rating:", analytics["average_rating"])

    print("\nSentiment Summary:")
    print("Positive:", analytics["positive_count"],
          f'({analytics["positive_percentage"]}%)')

    print("Neutral:", analytics["neutral_count"],
          f'({analytics["neutral_percentage"]}%)')

    print("Negative:", analytics["negative_count"],
          f'({analytics["negative_percentage"]}%)')

    print("\nRating Distribution:")
    print(dict(zip(
        analytics["rating_labels"],
        analytics["rating_values"]
    )))

    print("\nMonthly Reviews:")
    print(dict(zip(
        analytics["monthly_labels"],
        analytics["monthly_values"]
    )))

    print("\nCommon Positive Words:")
    print(analytics["positive_words"])

    print("\nCommon Negative Words:")
    print(analytics["negative_words"])
