import json
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
ROOT_DIR = BASE_DIR.parent

# Load extracted resume data
extraction_results = json.loads(
    (ROOT_DIR / "First_Half" / "outputs" /
     "extraction_results.json").read_text(encoding="utf-8")
)

# Load existing LLM matching results
matching_results = json.loads(
    (OUTPUT_DIR / "matching_results.json").read_text(
        encoding="utf-8"
    )
)

# Store candidate skills
candidate_skills = {}

for item in extraction_results:
    data = item.get("extracted_data", {})

    if not data:
        continue

    name = data.get("candidate_name")

    candidate_skills[name] = {
        skill.strip().lower()
        for skill in data.get("skills", [])
    }

comparison_results = []

for item in matching_results:

    name = item["candidate_name"]
    job = item["job"]
    llm_score = item["score"]

    # Read original job description
    jd = (
        BASE_DIR / "job_descriptions" / f"{job}.txt"
    ).read_text(encoding="utf-8")

    required_skills = set()

    for line in jd.splitlines():
        if line.lower().startswith("required skills:"):
            required_skills = {
                skill.strip().lower()
                for skill in line.split(":", 1)[1].split(",")
                if skill.strip()
            }

    if name not in candidate_skills or not required_skills:
        print(f"Skipping incomplete data: {name} - {job}")
        continue

    skills = candidate_skills[name]
    matched = skills & required_skills

    keyword_score = round(
        len(matched) / len(required_skills) * 100, 2
    )

    difference = round(
        abs(llm_score - keyword_score), 2
    )

    comparison_results.append({
        "job": job,
        "candidate_name": name,
        "keyword_score": keyword_score,
        "llm_score": llm_score,
        "score_difference": difference
    })

    print(
        f"{name} | {job} | "
        f"Keyword: {keyword_score} | LLM: {llm_score}"
    )

# Save comparison CSV
output_file = OUTPUT_DIR / "keyword_comparison.csv"

with output_file.open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "job",
            "candidate_name",
            "keyword_score",
            "llm_score",
            "score_difference"
        ]
    )

    writer.writeheader()
    writer.writerows(comparison_results)

print(f"\nTotal comparisons: {len(comparison_results)}")
print("Keyword comparison saved successfully!")