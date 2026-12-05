
import spacy

from spacy.matcher import PhraseMatcher
from utils.skill_dictionary import SKILL_DICTIONARY


class SkillExtractor:

    def __init__(self):

        self.nlp = spacy.blank("en")

        self.matcher = PhraseMatcher(
            self.nlp.vocab,
            attr="LOWER"
        )

        for category, skills in SKILL_DICTIONARY.items():

            patterns = [
                self.nlp.make_doc(skill)
                for skill in skills
            ]

            self.matcher.add(category, patterns)

    def extract_skills(self, text: str):

        doc = self.nlp.make_doc(text)

        matches = self.matcher(doc)

        categorized_skills = {}

        for match_id, start, end in matches:

            category = self.nlp.vocab.strings[match_id]

            matched_text = doc[start:end].text

            canonical_skill = next(
                (
                    skill
                    for skill in SKILL_DICTIONARY[category]
                    if skill.lower() == matched_text.lower()
                ),
                matched_text
            )

            if category not in categorized_skills:
                categorized_skills[category] = set()

            categorized_skills[category].add(
                canonical_skill
            )

        result = {
            category: sorted(skills)
            for category, skills
            in categorized_skills.items()
        }

        total_skills = sum(
            len(skills)
            for skills in result.values()
        )

        return {
            "total_skills": total_skills,
            "categorized_skills": result
        }
