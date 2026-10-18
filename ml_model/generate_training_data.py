
import pandas as pd
from pathlib import Path

# Required skills for each career
career_skills = {
    "Data Analyst": [
        "Excel", "SQL", "Python", "Pandas",
        "Data Visualization", "Statistics", "Data Cleaning"
    ],
    "Web Developer": [
        "HTML", "CSS", "JavaScript", "Git", "React"
    ],
    "AI/ML Engineer": [
        "Python", "SQL", "Machine Learning",
        "Statistics", "Deep Learning", "Pandas"
    ],
    "Java Developer": [
        "Java", "SQL", "Git", "Linux"
    ],
    "Python Developer": [
        "Python", "Flask", "SQL", "Git", "Linux"
    ],
    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Python", "Flask", "SQL", "Git"
    ],
    "Data Scientist": [
        "Python", "SQL", "Pandas", "Statistics",
        "Data Cleaning", "Machine Learning",
        "Data Visualization"
    ],
    "Generative AI Engineer": [
        "Python", "Generative AI", "Prompt Engineering",
        "Flask", "Machine Learning"
    ],
    "Cybersecurity Analyst": [
        "Cybersecurity", "Computer Networks", "Linux", "Python"
    ],
    "Cloud Engineer": [
        "AWS", "Linux", "Docker", "Computer Networks", "Git"
    ],
    "DevOps Engineer": [
        "Linux", "Docker", "CI/CD", "AWS", "Git"
    ],
    "Database Administrator": [
        "SQL", "Python", "Linux", "Computer Networks"
    ],
    "Business Analyst": [
        "Excel", "Advanced Excel", "SQL", "Power BI",
        "Business Analytics", "Business Communication",
        "Data Visualization", "Data Cleaning",
        "Accounting Fundamentals", "Requirements Analysis"
    ],
    "Power BI Developer": [
        "Power BI", "Excel", "Advanced Excel", "SQL",
        "Data Visualization", "Data Cleaning",
        "Business Analytics"
    ],
    "UI/UX Designer": [
        "Figma", "HTML", "CSS", "JavaScript",
        "UI Design", "UX Research", "Wireframing", "Prototyping"
    ]
}

# Create one consistent feature column for every skill
all_skills = sorted({
    skill
    for skills in career_skills.values()
    for skill in skills
})

rows = []

# Create training examples for each career
for career, required_skills in career_skills.items():

    # Example 1: All required skills are present
    rows.append({
        **{skill: int(skill in required_skills)
           for skill in all_skills},
        "Career": career
    })

    # Additional examples: one required skill is missing
    for missing_skill in required_skills:
        student_skills = set(required_skills)
        student_skills.remove(missing_skill)

        rows.append({
            **{skill: int(skill in student_skills)
               for skill in all_skills},
            "Career": career
        })

# Save the CSV in the same folder as this script
output_file = Path(__file__).resolve().parent / "training_data.csv"

data = pd.DataFrame(rows, columns=all_skills + ["Career"])
data.to_csv(output_file, index=False)

print("Training dataset created successfully!")
print("Dataset location:", output_file)
print("Total training examples:", len(data))
print("Total skill features:", len(all_skills))
print("Total careers:", data["Career"].nunique())
print("\nCareer labels:")
print(sorted(data["Career"].unique()))
print("\nDataset preview:")
print(data.head())
