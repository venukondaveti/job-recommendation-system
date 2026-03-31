import re
import os
import json
import streamlit as st
import spacy

PATTERNS_FILE = "jz_skill_patterns.jsonl"

SKILLS = [
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "c", "r", "go",
    "rust", "kotlin", "swift", "php", "ruby", "scala", "matlab", "bash", "perl",
    "dart", "elixir", "haskell", "lua", "groovy",

    # Web Frontend
    "html", "css", "react", "angular", "vue", "bootstrap", "tailwind",
    "jquery", "sass", "webpack", "next.js", "nuxt.js", "gatsby",

    # Web Backend
    "django", "flask", "fastapi", "spring boot", "node.js", "express",
    "rest api", "graphql", "grpc", "asp.net", "laravel", "rails",

    # Data / ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "reinforcement learning", "transfer learning",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "matplotlib", "seaborn", "opencv", "transformers", "huggingface",
    "data analysis", "data science", "statistics", "tableau", "power bi",
    "feature engineering", "model deployment", "time series", "xgboost",
    "lightgbm", "random forest", "neural network", "bert", "gpt",
    "ai", "artificial intelligence", "chatbot",

    # Databases
    "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis", "firebase",
    "oracle", "cassandra", "elasticsearch", "dynamodb", "neo4j", "supabase",

    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "ci/cd", "linux", "bash scripting", "git", "github",
    "gitlab", "bitbucket", "nginx", "apache", "hadoop", "spark",

    # Tools
    "jupyter", "vscode", "postman", "streamlit", "excel", "jira",
    "confluence", "figma", "notion", "slack", "canva", "adobe xd",
    "sketch", "invision", "zeplin", "miro",

    # UI/UX Skills
    "ui/ux", "wireframing", "prototyping", "user research",
    "visual design", "responsive design", "color theory", "typography",
    "interaction design", "usability testing", "design thinking",
    "user centered design", "information architecture", "user flows",
    "mockup", "accessibility", "ux writing", "motion design",
    "design systems", "product design", "interface design",
    "mobile design", "web design", "ux design", "ui design",

    # Soft Skills
    "problem solving", "communication", "teamwork", "time management",
    "leadership", "collaboration", "critical thinking", "agile", "scrum",
    "analytical thinking", "research", "presentation", "mentoring",
    "creativity", "adaptability", "attention to detail",
]


def generate_patterns_if_missing():
    needs_regen = True
    if os.path.exists(PATTERNS_FILE):
        try:
            with open(PATTERNS_FILE, "r", encoding="utf-8") as f:
                first_line = f.readline()
                json.loads(first_line)
                needs_regen = False
        except Exception:
            needs_regen = True

    if needs_regen:
        print("Generating skill patterns locally...")
        with open(PATTERNS_FILE, "w", encoding="utf-8") as f:
            for skill in SKILLS:
                tokens = skill.split()
                pattern = {
                    "label": "SKILL",
                    "pattern": [{"LOWER": t.lower()} for t in tokens]
                }
                f.write(json.dumps(pattern) + "\n")
        print(f"Generated {len(SKILLS)} skill patterns.")


@st.cache_resource
def load_nlp():
    generate_patterns_if_missing()
 
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        from spacy.cli import download
        download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")

    ruler = nlp.add_pipe("entity_ruler", before="ner")
    ruler.from_disk(PATTERNS_FILE)

    return nlp


def extract_skills(text):
    nlp = load_nlp()
    doc = nlp(text[:5000])

    skills = set()
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            skill = ent.text.strip().lower()
            if len(skill) > 1:
                skills.add(skill)

    return sorted(skills)


def extract_email(text):
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else ""


def extract_phone(text):
    match = re.search(r'(\+91[\s-]?)?[6-9]\d{9}', text)
    return match.group(0) if match else ""


def extract_name(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    return lines[0] if lines else ""


def extract_graduation_year(text):
    years = re.findall(r'\b(20\d{2})\b', text)
    return max(list(set(years))) if years else []


def extract_all_entities(text):
    entities = {
        "Name":                [extract_name(text)],
        "Email Address":       [extract_email(text)],
        "Phone":               [extract_phone(text)],
        "Skills":              extract_skills(text),
        "Designation":         [],
        "Companies worked at": [],
        "College Name":        [],
        "Degree":              [],
        "Graduation Year":     extract_graduation_year(text),
        "Location":            [],
        "Years of Experience": [],
    }

    return {k: [v for v in vals if v] for k, vals in entities.items()}