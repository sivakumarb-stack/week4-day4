# Week 4 Day 4 - AI Resume Analyzer

## Project Overview
An AI-powered resume analyzer using a local LLM
to extract structured information from PDF and TXT resumes.

## Technologies Used
- Python
- Ollama
- Qwen2.5:1.5b
- PyMuPDF
- Pandas
- Tiktoken
- JSON Schema
- Requests

## Task 1 - Resume Processing
- Generated 8 dummy resumes.
- Extracted text from PDF and TXT files.
- Calculated character and token counts.
- Handled empty and scanned documents.

## Task 2 - Structured Extraction
- Created a JSON schema.
- Developed a system prompt.
- Integrated a local LLM.
- Extracted structured candidate information.
- Saved results in JSON format.
- Compared 18 fields across 3 sample resumes.

## Bonus - Skill Evidence
- V2: Evidence-based prompting.
- Detected hallucinated evidence.
- V3: Improved prompt using an example.
- Verified supporting text against original resumes.
- All 8 resumes passed automated evidence checks.

## How to Run

Install dependencies:
```bash
pip install -r First_Half/requirements.txt
```

Download the local model:
```bash
ollama pull qwen2.5:1.5b
```

Run the scripts:
```bash
python First_Half/generate_resumes.py
python First_Half/task_1.py
python First_Half/test_resume.py
python First_Half/task_2.py
python First_Half/bonus.py
```

## Conclusion
Example-based prompting improved evidence extraction
and reduced unsupported evidence in the tested resumes.