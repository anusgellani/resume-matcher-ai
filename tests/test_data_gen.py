from datetime import datetime

from matcher.data_gen import generate_dataset, write_dataset


def test_same_seed_same_data():
    assert generate_dataset(seed=42) == generate_dataset(seed=42)


def test_same_seed_same_bytes(tmp_path):
    write_dataset(generate_dataset(seed=42), tmp_path / "a")
    write_dataset(generate_dataset(seed=42), tmp_path / "b")
    for name in ("candidates", "jobs", "outcomes"):
        first = (tmp_path / "a" / f"{name}.jsonl").read_bytes()
        assert first == (tmp_path / "b" / f"{name}.jsonl").read_bytes()


def test_different_seed_differs():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)


def test_counts_and_integrity():
    data = generate_dataset()
    assert [len(data[k]) for k in ("candidates", "jobs", "outcomes")] == [300, 60, 1200]
    ids = {c["candidate_id"] for c in data["candidates"]}
    posted = {j["job_id"]: datetime.fromisoformat(j["created_at"]) for j in data["jobs"]}
    pairs = set()
    for row in data["outcomes"]:
        assert row["candidate_id"] in ids
        assert datetime.fromisoformat(row["applied_at"]) >= posted[row["job_id"]]
        assert row["shortlisted"] in (0, 1)
        pairs.add((row["candidate_id"], row["job_id"]))
    assert len(pairs) == 1200


def test_messy_and_sparse_profiles_exist():
    candidates = generate_dataset()["candidates"]
    skills = [s for c in candidates for s in c["raw_skills"]]
    assert any(s != s.strip() for s in skills)
    assert "NodeJS" in skills and "Node.js" in skills
    assert any(c["years_exp"] == 0 and len(c["raw_skills"]) <= 2 for c in candidates)
