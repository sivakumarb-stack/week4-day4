from pathlib import Path
import pymupdf
import re
import tiktoken
import pandas as pd

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

encoder = tiktoken.get_encoding("cl100k_base")


# Clean resume text
def clean_text(text):
    text = re.sub(
        r"(?im)^\s*page\s+\d+(?:\s+of\s+\d+)?\s*$",
        "", text
    )
    text = re.sub(r"(?im)^\s*RESUME\s*$", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n", "\n", text)
    return text.strip()


# Read PDF and TXT resumes
def read_resume(path):
    path = Path(path)

    if path.suffix.lower() == ".pdf":
        with pymupdf.open(str(path)) as doc:
            text = "\n".join(
                page.get_text() for page in doc
            )

        if not text.strip():
            raise ValueError(
                "No text found (empty or scanned PDF)"
            )

    elif path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8")

    else:
        raise ValueError("Unsupported file format")

    text = clean_text(text)

    if not text:
        raise ValueError("Empty resume")

    return text


# Process all resumes
def main():
    results = []

    for path in sorted(RESUME_DIR.iterdir()):
        if not path.is_file():
            continue

        try:
            text = read_resume(path)

            characters = len(text)
            tokens = len(encoder.encode(text))

            print(
                f"{path.name}: "
                f"{characters} characters, "
                f"{tokens} tokens"
            )

            results.append({
                "resume": path.name,
                "characters": characters,
                "tokens": tokens,
                "status": "Success"
            })

        except Exception as e:
            print(f"{path.name}: Error - {e}")

            results.append({
                "resume": path.name,
                "characters": 0,
                "tokens": 0,
                "status": str(e)
            })

    df = pd.DataFrame(results)

    df.to_csv(
        OUTPUT_DIR / "resume_statistics.csv",
        index=False
    )

    print("\nResults saved successfully!")


if __name__ == "__main__":
    main()