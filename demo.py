"""Offline portfolio example. No external services are called."""
import argparse
import json
from pathlib import Path

def run_batch(fetch, max_attempts=3):
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")
    for attempt in range(max_attempts):
        try:
            rows = fetch()
            break
        except OSError as exc:
            if attempt == max_attempts - 1:
                raise RuntimeError("Could not load the product queue") from exc
    if not isinstance(rows, list):
        raise ValueError("The product queue must be a JSON array")
    report, seen = [], set()
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            report.append({"row": index, "status": "validation_failed", "detail": "expected an object"})
            continue
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            report.append({"row": index, "status": "validation_failed", "detail": "id required"})
            continue
        if item_id in seen:
            report.append({"id": item_id, "status": "duplicate_skipped"})
            continue
        seen.add(item_id)
        title, price, stock = row.get("title"), row.get("price"), row.get("stock")
        if (not isinstance(title, str) or not title.strip() or
                type(price) is not int or price < 1 or type(stock) is not int or stock < 1):
            report.append({"id": item_id, "status": "validation_failed",
                           "detail": "title and positive integer price/stock required"})
            continue
        report.append({"id": item_id, "status": "mock_submitted_for_review"})
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", type=Path, nargs="?",
                        default=Path(__file__).parent / "examples" / "products.json")
    args = parser.parse_args()
    try:
        report = run_batch(lambda: json.loads(args.queue.read_text(encoding="utf-8")))
    except (RuntimeError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
