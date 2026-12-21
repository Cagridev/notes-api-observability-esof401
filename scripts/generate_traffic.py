import random
import sys
import time
from collections import Counter

import httpx

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
ROUNDS = 300

ACTIONS = ["create", "list", "get", "missing", "invalid", "slow", "health"]
WEIGHTS = [20, 20, 20, 10, 8, 7, 15]


def main():
    status_counts = Counter()
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        for i in range(ROUNDS):
            action = random.choices(ACTIONS, weights=WEIGHTS)[0]
            if action == "create":
                r = client.post("/notes", json={"title": f"Note {i}", "content": "generated"})
            elif action == "list":
                r = client.get("/notes")
            elif action == "get":
                r = client.get(f"/notes/{random.randint(1, 5)}")
            elif action == "missing":
                r = client.get(f"/notes/{random.randint(1000, 9999)}")
            elif action == "invalid":
                r = client.post("/notes", json={"title": ""})
            elif action == "slow":
                r = client.get("/slow")
            else:
                r = client.get("/health")
            status_counts[r.status_code] += 1
            time.sleep(0.2)
    print("Done. Responses by status code:", dict(status_counts))


if __name__ == "__main__":
    main()