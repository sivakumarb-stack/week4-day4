from pathlib import Path
import json
import requests
from jsonschema import validate
from task_1 import read_resume

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
PROMPT_DIR = BASE_DIR / "prompts"
OUTPUT_DIR = BASE_DIR / "outputs"

MODEL = "qwen2.5:1.5b"
API_URL = "http://localhost:11434/api/chat"

# Load existing schema
schema = json.loads(
    (PROMPT_DIR / "resume_schema.json").read_text(
        encoding="utf-8"
    )
)

# Extend schema with skill evidence
schema["properties"]["skill_evidence"] = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "skill": {"type": "string"},
            "evidence": {"type": "string"}
        },
        "required": ["skill", "evidence"],
        "additionalProperties": False
    }
}

schema["required"].append("skill_evidence")

# Save extended schema
(PROMPT_DIR / "resume_schema_v2.json").write_text(
    json.dumps(schema, indent=4),
    encoding="utf-8"
)

# Load prompt V2
system_prompt = (
    PROMPT_DIR / "system_prompt_v3.txt"
).read_text(encoding="utf-8")

results = []

for path in sorted(RESUME_DIR.iterdir()):

    if path.suffix.lower() not in [".pdf", ".txt"]:
        continue

    print(f"\nProcessing: {path.name}", flush=True)

    try:
        text = read_resume(path)

        payload = {
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            "format": schema,
            "stream": False,
            "options": {"temperature": 0}
        }

        response = requests.post(
            API_URL,
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        result = json.loads(
            response.json()["message"]["content"]
        )

        validate(instance=result, schema=schema)

        verified_skills = set()

        for item in result["skill_evidence"]:

            skill = item["skill"]
            evidence = item["evidence"]

            verified = (
                bool(evidence.strip())
                and evidence in text
                and skill in result["skills"]
                and skill.casefold() in evidence.casefold()
            )

            item["verified"] = verified

            if verified:
                verified_skills.add(skill)

            print(f"{skill}: {verified}")

        all_verified = (
            verified_skills == set(result["skills"])
            and all(
                item["verified"]
                for item in result["skill_evidence"]
            )
        )

        results.append({
            "resume": path.name,
            "extracted_data": result,
            "all_evidence_verified": all_verified
        })

        print(f"All evidence verified: {all_verified}")

    except Exception as e:
        print(f"Error: {e}")

        results.append({
            "resume": path.name,
            "error": str(e)
        })

# Save bonus results separately
(OUTPUT_DIR / "bonus_results_v3.json").write_text(
    json.dumps(results, indent=4),
    encoding="utf-8"
)

print("\nBonus results saved successfully!")