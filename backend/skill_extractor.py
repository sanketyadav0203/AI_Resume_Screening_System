"""Extract contact details, skills and resume sections."""
import re

# Display name -> extra spellings. Add your own skills here.
SKILLS = {
    "Python": [], "Java": [], "JavaScript": ["js"], "TypeScript": [], "C++": [], "C#": [],
    "PHP": [], "Golang": [], "R Programming": [], "SQL": [], "MySQL": [], "PostgreSQL": ["postgres"],
    "MongoDB": [], "HTML": ["html5"], "CSS": ["css3"], "React": ["react.js", "reactjs"],
    "Angular": [], "Node.js": ["nodejs"], "Django": [], "Flask": [], "FastAPI": [],
    "Spring Boot": [], "REST API": ["rest apis", "restful api", "restful apis"],
    "Machine Learning": ["ml"], "Deep Learning": [], "NLP": ["natural language processing"],
    "Computer Vision": [], "Data Analysis": ["data analytics"], "Data Visualization": [],
    "Statistics": [], "Pandas": [], "NumPy": [], "Scikit-learn": ["sklearn", "scikit learn"],
    "TensorFlow": [], "PyTorch": [], "NLTK": [], "spaCy": [], "Power BI": ["powerbi"],
    "Tableau": [], "Excel": ["ms excel"], "AWS": ["amazon web services"], "Azure": [],
    "GCP": ["google cloud"], "Docker": [], "Kubernetes": [], "Git": [], "Linux": [],
    "CI/CD": ["ci cd"], "Jenkins": [], "Selenium": [], "Agile": [], "Scrum": [],
    "Communication": [], "Leadership": [], "Recruitment": ["talent acquisition"],
    "Payroll": [], "SEO": [], "AutoCAD": [], "Figma": [],
}

HEADINGS = {
    "education": ["education", "academic background", "qualifications"],
    "experience": ["experience", "work experience", "professional experience", "employment history", "internships"],
    "certifications": ["certifications", "certificates", "licenses and certifications"],
    "projects": ["projects", "academic projects", "personal projects"],
    "other": ["skills", "technical skills", "summary", "profile", "objective", "achievements",
              "languages", "hobbies", "interests", "references"],
}


def extract_skills(text):
    low = text.lower()
    found = []
    for skill, aliases in SKILLS.items():
        names = [skill.lower()] + aliases
        if any(re.search(rf"(?<![\w+#]){re.escape(n)}(?![\w+#])", low) for n in names):
            found.append(skill)
    return found


def extract_sections(text):
    sections = {key: [] for key in HEADINGS}
    current = None
    for line in text.splitlines():
        line = line.strip()
        head, _, rest = line.partition(":")
        key = next((k for k, v in HEADINGS.items() if head.strip().lower() in v), None)
        if key:
            current, line = key, rest.strip()
        if current and line:
            sections[current].append(line)
    return {k: "\n".join(v) for k, v in sections.items() if k != "other"}


def extract_name(text):
    for line in [l.strip() for l in text.splitlines() if l.strip()][:8]:
        line = re.sub(r"^name\s*:\s*", "", line, flags=re.I).split("|")[0].strip()
        if (re.fullmatch(r"[^\W\d_]+\.?(?:[ '\-][^\W\d_]+\.?){1,3}", line)
                and line.lower() not in ("curriculum vitae", "resume")
                and not any(line.lower() in v for v in HEADINGS.values())):
            return line.title()
    return "Not found"


def extract_info(text):
    email = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
    phone = "Not found"
    for match in re.finditer(r"(?<![\w])\+?\d[\d \-().]{8,17}\d(?!\w)", text):
        if 10 <= len(re.sub(r"\D", "", match.group())) <= 13:
            phone = match.group().strip()
            break
    return {
        "name": extract_name(text),
        "email": email.group() if email else "Not found",
        "phone": phone,
        "skills": extract_skills(text),
        **extract_sections(text),
    }


def analyze_job(text):
    degrees = r"\b(b\.?tech|m\.?tech|b\.?e\.|b\.?sc|m\.?sc|bca|mca|mba|bachelor'?s?|master'?s?|ph\.?d|diploma)"
    years = re.search(r"(\d+)\s*\+?\s*(?:-\s*\d+\s*)?years?", text, re.I)
    return {
        "skills": extract_skills(text),
        "education": sorted({m.lower() for m in re.findall(degrees, text, re.I)}),
        "min_years": int(years.group(1)) if years else None,
    }
