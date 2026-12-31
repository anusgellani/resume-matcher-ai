"""Seeded synthetic data: candidates, jobs and application outcomes."""

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Fixed window (never "now"), so output does not depend on the run date.
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
WINDOW_DAYS = 181  # 1 Jan to 30 Jun 2026

CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad",
          "Multan", "Peshawar", "Burewala", "Remote"]

ROLES = {
    "Backend Developer": ["Python", "FastAPI", "SQL", "Docker", "Git", "REST APIs"],
    "Frontend Developer": ["JavaScript", "React", "HTML", "CSS", "TypeScript", "Git"],
    "Full Stack Developer": ["JavaScript", "Node.js", "React", "SQL", "Git", "Docker"],
    "Data Analyst": ["SQL", "Excel", "Python", "Power BI", "Statistics", "Pandas"],
    "ML Engineer": ["Python", "Machine Learning", "scikit-learn", "Pandas", "SQL", "Docker"],
}

ALIASES = {
    "Node.js": ["NodeJS", "node js"],
    "JavaScript": ["JS", "Javascript"],
    "TypeScript": ["TS"],
    "Machine Learning": ["ML", "machine-learning"],
    "scikit-learn": ["sklearn", "Scikit Learn"],
    "React": ["ReactJS", "React.js"],
    "SQL": ["MySQL", "sql server"],
}


def _timestamp(rng, earliest=START):
    end = START + timedelta(days=WINDOW_DAYS)
    seconds = int((end - earliest).total_seconds())
    return earliest + timedelta(seconds=rng.randrange(seconds))


def _messy(rng, skill):
    """Return the skill with realistic noise: alias, casing or stray spaces."""
    if skill in ALIASES and rng.random() < 0.35:
        skill = rng.choice(ALIASES[skill])
    roll = rng.random()
    if roll < 0.10:
        return skill.lower()
    if roll < 0.15:
        return skill.upper()
    if roll < 0.20:
        return skill.lower() + " "
    return skill


def _candidates(rng, count):
    rows, true_skills = [], {}
    all_skills = sorted({s for skills in ROLES.values() for s in skills})
    for i in range(1, count + 1):
        cid = f"C{i:04d}"
        role = rng.choice(list(ROLES))
        years = rng.choices([0, 1, 2, 3, 5, 8, 12], weights=[25, 20, 18, 15, 12, 7, 3])[0]
        sparse = years == 0 and rng.random() < 0.5
        size = rng.randint(0, 2) if sparse else rng.randint(3, 6)
        skills = rng.sample(ROLES[role], size)
        if not sparse and rng.random() < 0.4:
            extra = rng.choice(all_skills)
            if extra not in skills:
                skills.append(extra)
        raw = [_messy(rng, s) for s in skills]
        city = rng.choice(CITIES)
        level = "Fresh graduate" if years == 0 else f"{years} years of experience"
        text = f"{level} from {city} seeking a {role} role."
        if raw:
            text += " Skills: " + ", ".join(raw) + "."
        rows.append({"candidate_id": cid, "city": city, "years_exp": years,
                     "raw_skills": raw, "resume_text": text})
        true_skills[cid] = set(skills)
    return rows, true_skills


def _jobs(rng, count):
    rows, required = [], {}
    for i in range(1, count + 1):
        jid = f"J{i:03d}"
        title = rng.choice(list(ROLES))
        picked = rng.sample(ROLES[title], 5)
        # Jobs are posted in the first 4 months so there is time to apply.
        created = START + timedelta(seconds=rng.randrange(120 * 86400))
        rows.append({"job_id": jid, "title": title,
                     "required_skills": [_messy(rng, s) for s in picked[:3]],
                     "preferred_skills": [_messy(rng, s) for s in picked[3:]],
                     "created_at": created.isoformat()})
        required[jid] = set(picked[:3])
    return rows, required


def _outcomes(rng, count, candidates, jobs, true_skills, required):
    pairs = [(c["candidate_id"], j) for c in candidates for j in jobs]
    rows = []
    for cid, job in rng.sample(pairs, count):
        jid = job["job_id"]
        overlap = len(true_skills[cid] & required[jid]) / len(required[jid])
        shortlisted = int(rng.random() < 0.05 + 0.65 * overlap)
        applied = _timestamp(rng, datetime.fromisoformat(job["created_at"]))
        rows.append({"candidate_id": cid, "job_id": jid,
                     "applied_at": applied.isoformat(), "shortlisted": shortlisted})
    return sorted(rows, key=lambda r: (r["applied_at"], r["candidate_id"], r["job_id"]))


def generate_dataset(seed=42, n_candidates=300, n_jobs=60, n_outcomes=1200):
    """Build the whole dataset from one private random generator."""
    rng = random.Random(seed)
    candidates, true_skills = _candidates(rng, n_candidates)
    jobs, required = _jobs(rng, n_jobs)
    outcomes = _outcomes(rng, n_outcomes, candidates, jobs, true_skills, required)
    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_dataset(dataset, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in dataset.items():
        # newline="\n" keeps files byte-identical on Windows and Linux.
        with open(out / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for row in rows:
                f.write(json.dumps(row) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/synthetic")
    args = parser.parse_args()
    dataset = generate_dataset(args.seed)
    write_dataset(dataset, args.out)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)}")


if __name__ == "__main__":
    main()
