from pathlib import Path
import json
import requests
from jsonschema import validate
from task_1 import read_resume

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
PROMPT_DIR = BASE_DIR / "prompts"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

MODEL = "qwen2.5:1.5b"
API_URL = "http://localhost:11434/api/chat"

# Load JSON schema
schema = json.loads(
    (PROMPT_DIR / "resume_schema.json").read_text(
        encoding="utf-8"
    )
)

# Load system prompt
system_prompt = (
    PROMPT_DIR / "system_prompt_v1.txt"
).read_text(encoding="utf-8")


def extract_resume(text):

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
        "options": {
            "temperature": 0
        }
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

    # Validate JSON against schema
    validate(instance=result, schema=schema)

    return result


def main():

    results = []

    for path in sorted(RESUME_DIR.iterdir()):

        if path.suffix.lower() not in [".pdf", ".txt"]:
            continue

        print(f"\nProcessing: {path.name}", flush=True)

        try:
            text = read_resume(path)
            result = extract_resume(text)

            results.append({
                "resume": path.name,
                "extracted_data": result
            })

            print(json.dumps(result, indent=4))
            print("Status: Success")

        except Exception as e:
            print(f"Error: {e}")

            results.append({
                "resume": path.name,
                "error": str(e)
            })

    output_file = OUTPUT_DIR / "extraction_results.json"

    output_file.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8"
    )

    print("\nAll results saved to extraction_results.json")


if __name__ == "__main__":
    main()