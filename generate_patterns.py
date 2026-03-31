import json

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

    # Databases
    "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis", "firebase",
    "oracle", "cassandra", "elasticsearch", "dynamodb", "neo4j", "supabase",

    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "ci/cd", "linux", "bash scripting", "git", "github",
    "gitlab", "bitbucket", "nginx", "apache", "hadoop", "spark",

    # Tools
    "jupyter", "vscode", "postman", "streamlit", "excel", "jira",
    "confluence", "figma", "notion", "slack",

    # Soft Skills
    "problem solving", "communication", "teamwork", "time management",
    "leadership", "collaboration", "critical thinking", "agile", "scrum",
    "analytical thinking", "research", "presentation", "mentoring",
]


def skill_to_pattern(skill):
    tokens = skill.split()
    return [{"LOWER": t.lower()} for t in tokens]


patterns = []
for skill in SKILLS:
    patterns.append({
        "label": "SKILL",
        "pattern": skill_to_pattern(skill)
    })

with open("jz_skill_patterns.jsonl", "w", encoding="utf-8") as f:
    for p in patterns:
        f.write(json.dumps(p) + "\n")

print(f"Generated {len(patterns)} skill patterns → jz_skill_patterns.jsonl")