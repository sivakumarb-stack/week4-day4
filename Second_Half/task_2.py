import json
import requests
import pandas as pd
from pathlib import Path
from pydantic import BaseModel, Field

# Folder configuration
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

JD_DIR = BASE_DIR / "job_descriptions"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

MODEL = "qwen2.5:1.5b"
OLLAMA_URL = "http://localhost:11434/api/generate"

# Load matching prompt
SYSTEM_PROMPT = (
    BASE_DIR / "prompts" / "matching_prompt.txt"
).read_text(encoding="utf-8")

# Load extracted resumes from First Half
RESUME_FILE = (
    ROOT_DIR / "First_Half" / "outputs"
    / "extraction_results.json"
)


# Validate matching response
class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    reasoning: str


def match_resume(resume, job_description):

    # Use job-related information only
    candidate = {
        key: resume.get(key)
        for key in [
            "skills",
            "years_of_experience",
            "education"
        ]
    }

    prompt = f"""
JOB DESCRIPTION:
{job_description}

RESUME DATA:
{json.dumps(candidate, indent=2)}

Return only valid JSON.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "system": SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "format": MatchResult.model_json_schema(),
            "options": {
                "temperature": 0
            }
        },
        timeout=180
    )

    response.raise_for_status()

    result = response.json()

    validated = MatchResult.model_validate_json(
        result["response"]
    )

    return validated.model_dump()


def main():

    resumes = json.loads(
        RESUME_FILE.read_text(encoding="utf-8")
    )

    results = []
    consistency_results = []

    for jd_path in sorted(JD_DIR.glob("*.txt")):

        job_description = jd_path.read_text(
            encoding="utf-8"
        )

        print(f"\nJob: {jd_path.stem}")

        job_results = []

        for index, item in enumerate(resumes, start=1):

            resume = item.get("extracted_data")

            if not isinstance(resume, dict):
                print(f"Skipping resume {index}: No extracted data")
                continue

            name = resume.get("candidate_name") or f"Candidate {index}"

            try:

                result = match_resume(
                    resume,
                    job_description
                )

                record = {
                    "job": jd_path.stem,
                    "candidate_name": name,
                    **result
                }

                job_results.append(record)

                print(f"{name}: {result['score']}/100")

                # Consistency test on first successful candidate
                if job_results:

                    scores = [result["score"]]

                    try:
                        for _ in range(1):

                            repeated = match_resume(
                                resume,
                                job_description
                            )

                            scores.append(repeated["score"])

                        consistency_results.append({
                            "job": jd_path.stem,
                            "candidate_name": name,
                            "scores": scores,
                            "score_difference": max(scores) - min(scores),
                            "consistent": len(set(scores)) == 1
                        })

                    except Exception as e:
                        print(f"Consistency test error: {e}")

            except Exception as e:
                print(f"Error for {name}: {e}")

        # Rank sample candidates by score
        job_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        for rank, record in enumerate(job_results, start=1):
            record["rank"] = rank

        results.extend(job_results)

    # Save matching results
    (OUTPUT_DIR / "matching_results.json").write_text(
        json.dumps(results, indent=4),
        encoding="utf-8"
    )

    # Save candidate ranking
    pd.DataFrame(results).to_csv(
        OUTPUT_DIR / "candidate_ranking.csv",
        index=False
    )

    # Save consistency test
    (OUTPUT_DIR / "consistency_results.json").write_text(
        json.dumps(consistency_results, indent=4),
        encoding="utf-8"
    )

    print(f"\nTotal successful matches: {len(results)}/16")
    print("Matching results saved successfully!")


if __name__ == "__main__":
    main()