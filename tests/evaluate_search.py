import json
import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.services import HybridProductSearch

def evaluate():

    search = HybridProductSearch()

    with open("eval/queries.json", "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    correct = 0
    failures = []

    print("\n========== SEARCH EVALUATION ==========\n")

    for test in test_cases:

        query = test["query"]
        expected_id = test["expected_id"]

        results = search.hybrid_search(query, limit=1)

        if results:
            predicted_id = results[0]["product"]["id"]
        else:
            predicted_id = None

        is_correct = predicted_id == expected_id

        if is_correct:
            correct += 1
            status = "PASS"
        else:
            status = "FAIL"

            failures.append({
                "query": query,
                "expected": expected_id,
                "predicted": predicted_id
            })

        print(
            f"{status} | {query} | "
            f"Expected: {expected_id} | "
            f"Predicted: {predicted_id}"
        )

    total = len(test_cases)
    accuracy = (correct / total) * 100

    print("\n========== RESULTS ==========")
    print(f"Correct: {correct}/{total}")
    print(f"Accuracy: {accuracy:.2f}%")
    print("Baseline accuracy: 50.00%")

    print("\n========== FAILED QUERIES ==========")

    if failures:
        for failure in failures:
            print(
                f"{failure['query']} | "
                f"Expected: {failure['expected']} | "
                f"Predicted: {failure['predicted']}"
            )
    else:
        print("No failed queries!")


if __name__ == "__main__":
    evaluate()
