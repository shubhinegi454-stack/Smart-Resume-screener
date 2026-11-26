"""Skill dictionary + synonym map (the 'normalization' stage lives here).
Every surface form maps to one canonical skill, so 'JS' and 'JavaScript' count as the same skill.
Extend these lists as you see real resumes; this is the main lever for NER quality.
Single letters ('C', 'R') are left out on purpose: they cause too many false matches."""

CANONICAL = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "SQLite", "HTML", "CSS", "React", "Node.js", "Flask", "Django", "FastAPI", "REST API", "Git", "GitHub",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Linux", "Machine Learning", "Deep Learning", "NLP",
    "Computer Vision", "TensorFlow", "PyTorch", "scikit-learn", "Pandas", "NumPy", "Matplotlib", "Power BI",
    "Tableau", "Excel", "Data Analysis", "Data Visualization", "Statistics", "spaCy", "Hugging Face",
    "Transformers", "Agile", "Scrum", "Jira", "Selenium", "Spring Boot", "PHP", "Redis", "Kafka", "Spark",
    "Hadoop", "ETL", "Data Structures", "Algorithms", "OOP", "Database Design", "Data Cleaning", "NoSQL",
]

SYNONYMS = {
    "js": "JavaScript", "ts": "TypeScript", "cpp": "C++", "csharp": "C#", "html5": "HTML", "css3": "CSS",
    "nodejs": "Node.js", "node": "Node.js", "reactjs": "React", "react.js": "React",
    "ml": "Machine Learning", "dl": "Deep Learning", "natural language processing": "NLP",
    "sklearn": "scikit-learn", "scikit learn": "scikit-learn", "postgres": "PostgreSQL", "mongo": "MongoDB",
    "k8s": "Kubernetes", "amazon web services": "AWS", "google cloud": "GCP",
    "restful api": "REST API", "restful apis": "REST API", "rest apis": "REST API", "rest api": "REST API",
    "ms excel": "Excel", "microsoft excel": "Excel", "powerbi": "Power BI",
    "object oriented programming": "OOP", "object-oriented programming": "OOP",
    "huggingface": "Hugging Face", "pyspark": "Spark", "data viz": "Data Visualization",
    "no-sql": "NoSQL", "non-relational database": "NoSQL",
}

# Knowing a specific tool implies the general skill (one direction only):
# a resume with MySQL counts as having SQL, but a resume with only SQL does not count as having MySQL.
IMPLIES = {
    "MySQL": ["SQL"], "PostgreSQL": ["SQL"], "SQLite": ["SQL"], "MongoDB": ["NoSQL"], "Redis": ["NoSQL"],
    "Power BI": ["Data Visualization"], "Tableau": ["Data Visualization"], "Matplotlib": ["Data Visualization"],
    "Pandas": ["Data Analysis"], "scikit-learn": ["Machine Learning"], "TensorFlow": ["Deep Learning"], "PyTorch": ["Deep Learning"],
    "spaCy": ["NLP"], "Spring Boot": ["Java"], "Flask": ["Python"], "Django": ["Python"], "FastAPI": ["Python"],
    "React": ["JavaScript"], "Node.js": ["JavaScript"], "TypeScript": ["JavaScript"], "GitHub": ["Git"],
}


def all_patterns():
    """(surface_form, canonical) pairs fed to the spaCy EntityRuler."""
    pairs = [(c, c) for c in CANONICAL] + list(SYNONYMS.items())
    return pairs
