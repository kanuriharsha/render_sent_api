from flask import Flask, request, jsonify
import re
import os

app = Flask(__name__)

# ── WORD LISTS ─────────────────────────────────────────
positive_words = [
    'good', 'great', 'excellent', 'amazing',
    'love', 'fantastic', 'wonderful', 'perfect'
]

negative_words = [
    'bad', 'terrible', 'awful', 'hate',
    'horrible', 'worst', 'poor'
]

# ── SENTIMENT FUNCTION ─────────────────────────────────
def analyze_sentiment(clause):
    clause_lower = clause.lower()

    if "not good" in clause_lower:
        return "negative", 0.8

    has_positive = any(word in clause_lower for word in positive_words)
    has_negative = any(word in clause_lower for word in negative_words)

    if has_positive and has_negative:
        return "neutral", 0.6
    elif has_negative:
        return "negative", 0.8
    elif has_positive:
        return "positive", 0.85
    else:
        return "neutral", 0.5

# ── CLAUSE SPLITTER ────────────────────────────────────
def split_into_clauses(text):
    conjunctions = ['but', 'however', 'although', 'though', 'and', 'while', 'yet']
    sentences = [text]

    for conj in conjunctions:
        new_sentences = []
        for sentence in sentences:
            parts = re.split(rf'\s+{conj}\s+', sentence, flags=re.IGNORECASE)
            parts = [p.strip() for p in parts if p.strip()]
            new_sentences.extend(parts)
        sentences = new_sentences

    return sentences

# ── HOME ROUTE (fix 404) ───────────────────────────────
@app.route("/")
def home():
    return "Sentiment API is running ✅"

# ── API ROUTE ──────────────────────────────────────────
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "")

    clauses = split_into_clauses(text)

    results = []
    for clause in clauses:
        sentiment, score = analyze_sentiment(clause)
        results.append({
            "clause": clause,
            "sentiment": sentiment,
            "confidence": int(score * 100)
        })

    return jsonify({
        "input": text,
        "results": results
    })

# ── RUN (IMPORTANT FOR RENDER) ─────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
