"""Synthetic acceptance test for the WeFlow chapter 8 sales handoff."""
scores = {"C01": 0.8, "C02": 0.0, "C03": None}
catalog = {"C01": {"valve"}, "C02": {"oven"}, "C03": {"pump"}}
claims = {"C01": "valve", "C02": "oven"}
calls = []


def dashboard():
    missing = [k for k, v in scores.items() if v is None]
    review = [k for k in claims if claims[k] not in catalog[k]]
    leads = [k for k, v in scores.items() if v and k not in review]
    print("Scored", len(scores) - len(missing), "of", len(scores),
          "Candidates", leads, "Retry", missing, "Check source", review)
    return leads, missing, review


assert dashboard() == (["C01"], ["C03"], [])
for click in range(2):
    for key, score in scores.items():
        if score is None:
            calls.append(key)
            scores[key], claims[key] = 0.9, "valve"
    assert dashboard() == (["C01"], [], ["C03"])
assert calls == ["C03"]
assert scores == {"C01": 0.8, "C02": 0.0, "C03": 0.9}
