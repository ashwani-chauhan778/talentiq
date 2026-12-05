
SKILL_ALIASES = {
    "llm": "LLM",
    "llms": "LLM",
    "large language model": "LLM",
    "large language models": "LLM",

    "react": "React",
    "react.js": "React",
    "reactjs": "React",

    "node.js": "Node.js",
    "nodejs": "Node.js",

    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",

    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",

    "rag": "RAG",
    "retrieval augmented generation": "RAG",
    "retrieval-augmented generation": "RAG",

    "nlp": "NLP",
    "natural language processing": "NLP",

    "javascript": "JavaScript",
    "js": "JavaScript",

    "typescript": "TypeScript",
    "ts": "TypeScript"
}


def normalize_skill(skill: str) -> str:

    cleaned = skill.strip().lower()

    return SKILL_ALIASES.get(
        cleaned,
        cleaned
    ).lower()


def normalize_skills(skills):

    return {
        normalize_skill(skill)
        for skill in skills
        if skill.strip()
    }
