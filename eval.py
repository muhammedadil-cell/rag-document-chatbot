import time
from store import build_index
from rag import answer, BUSY_MESSAGE

PDF = "samples/ml_basics_sample.pdf"

# (question, keywords: ethenkilum ellaam answer-il kandirikkanam)
ANSWERABLE = [
    ("What are the three main types of machine learning?", ["supervised", "unsupervised", "reinforcement"]),
    ("What is supervised learning?", ["label"]),
    ("What is unsupervised learning?", ["label"]),
    ("Which algorithm is a popular example of clustering?", ["k-means"]),
    ("What is reinforcement learning?", ["reward"]),
    ("What is a common train/test split?", ["80", "20"]),
    ("What is overfitting?", ["training data"]),
    ("What is underfitting?", ["simple"]),
    ("How does 5-fold cross-validation work?", ["average"]),
    ("Which is faster, RandomizedSearchCV or GridSearchCV?", ["randomizedsearchcv"]),
    ("What does the F1 score combine?", ["precision", "recall"]),
    ("Why can accuracy be misleading?", ["imbalanc"]),
    ("How is RMSE different from MAE?", ["square"]),
    ("What is a Random Forest?", ["tree"]),
    ("Summarize this document", ["machine learning"]),
]

# Document-il illatha chodyangal: "couldn't find" ennu parayanam
UNANSWERABLE = [
    "What is the capital of France?",
    "What is a neural network?",
    "Who won the 2022 football world cup?",
    "How do I bake a chocolate cake?",
    "What is the current price of Bitcoin?",
]


def main():
    build_index(PDF)

    correct, refused, errors, failures = 0, 0, 0, []

    for q, keywords in ANSWERABLE:
        text, _ = answer(q)
        if text == BUSY_MESSAGE:
            errors += 1
            failures.append((q, "SERVICE BUSY (rerun)"))
        else:
            ok = all(k.lower() in text.lower() for k in keywords)
            correct += ok
            if not ok:
                failures.append((q, text))
        time.sleep(5)

    for q in UNANSWERABLE:
        text, _ = answer(q)
        if text == BUSY_MESSAGE:
            errors += 1
            failures.append((q, "SERVICE BUSY (rerun)"))
        else:
            ok = "find that in the document" in text.lower()
            refused += ok
            if not ok:
                failures.append((q, text))
        time.sleep(5)

    total = len(ANSWERABLE) + len(UNANSWERABLE)
    print("\n=== RESULTS ===")
    print(f"Answerable correct: {correct}/{len(ANSWERABLE)}")
    print(f"Unanswerable correctly refused: {refused}/{len(UNANSWERABLE)}")
    print(f"Overall: {correct + refused}/{total} = {100 * (correct + refused) / total:.0f}%")
    if errors:
        print(f"Service errors (rerun for a valid score): {errors}")

    for q, text in failures:
        print(f"\nFAILED: {q}\nANSWER: {text}")


if __name__ == "__main__":
    main()