"""Small, explainable analytics and weak-topic rules based on real stored attempts."""
def accuracy(correct, total):
    return round(correct / total * 100, 1) if total else 0.0

def topic_summary(topic_rows, minimum_attempts=3):
    result = []
    for row in topic_rows:
        total = int(row["attempted"] or 0)
        correct = int(row["correct"] or 0)
        score = accuracy(correct, total)
        if total < minimum_attempts:
            label = "Not enough data"
        elif score < 60:
            label = "Needs practice"
        elif score >= 80:
            label = "Strong"
        else:
            label = "Developing"
        result.append({"topic": row["topic"], "attempted": total, "accuracy": score, "status": label})
    return result
