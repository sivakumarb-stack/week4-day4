from pathlib import Path
import fitz

resume_dir = Path(__file__).parent / "resumes"
resume_dir.mkdir(exist_ok=True)

candidates = [
    ("Arun Kumar", "Python, SQL, Machine Learning", 2, "BE CSE"),
    ("Priya Sharma", "Java, Spring Boot, MySQL", 3, "BTech IT"),
    ("Rahul Verma", "React, JavaScript, HTML, CSS", 1, "BSc CS"),
    ("Divya Ravi", "Python, Pandas, Power BI", 2, "MSc CS"),
    ("Karthik Raj", "AWS, Docker, Linux", 4, "BE ECE"),
    ("Sneha Patel", "Excel, SQL, Tableau", 1, "BCA"),
    ("Vijay Anand", "Python, NLP, LangChain", 3, "ME CSE"),
    ("Meena Devi", "C++, Git, Software Testing", 0, "BE IT")
]

for i, (name, skills, exp, education) in enumerate(candidates, 1):

    content = f"""RESUME

Candidate Name: {name}

Education: {education}

Skills: {skills}

Years of Experience: {exp}

Strengths: Communication, Teamwork, Problem Solving
"""

    if i <= 4:
        path = resume_dir / f"resume_{i:02d}.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), content, fontsize=12)
        doc.save(str(path))
        doc.close()
    else:
        path = resume_dir / f"resume_{i:02d}.txt"
        path.write_text(content, encoding="utf-8")

    print(f"Created: {path.name}")

print("\nAll 8 dummy resumes created successfully!")
