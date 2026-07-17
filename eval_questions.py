"""
Compact evaluation set for the Lumen Audio /ask endpoint.

This is intentionally small: it checks the behavior I care about most in this
assessment, especially refusing unsupported questions.
"""

from app import app


CASES = [
    {
        "question": "How long is the return window?",
        "expected_sources": {"refunds.md"},
        "must_include": "30",
    },
    {
        "question": "Can I send something back after delivery?",
        "expected_sources": {"refunds.md"},
        "must_include": "30",
    },
    {
        "question": "Do you offer a student discount?",
        "expected_sources": set(),
    },
    {
        "question": "Can I get a discount if my order is over 50 euro?",
        "expected_sources": set(),
    },
    {
        "question": "Can I cancel my order?",
        "expected_sources": {"order_changes.md"},
        "must_include": "1 hour",
    },
    {
        "question": "What if my item arrives faulty?",
        "expected_sources": {"faulty_items.md"},
        "must_include": "14 days",
    },
    {
        "question": "Do you ship to Canada?",
        "expected_sources": {"shipping.md"},
        "must_include": "EU and UK",
    },
    {
        "question": "Can I delete my account data?",
        "expected_sources": {"account_and_data.md"},
        "must_include": "30 days",
    },
    {
        "question": "Can I pay with PayPal?",
        "expected_sources": set(),
    },
]


def main():
    client = app.test_client()
    failed = False

    for case in CASES:
        response = client.post("/ask", json={"question": case["question"]})
        payload = response.get_json()
        sources = set(payload.get("sources", []))
        answer = payload.get("answer", "")

        source_ok = sources == case["expected_sources"]
        text_ok = case.get("must_include") is None or case["must_include"].lower() in answer.lower()
        ok = response.status_code == 200 and source_ok and text_ok
        failed = failed or not ok

        status = "pass" if ok else "FAIL"
        print(f"[{status}] {case['question']}")
        print(f"       answer : {answer}")
        print(f"       sources: {sorted(sources)}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
