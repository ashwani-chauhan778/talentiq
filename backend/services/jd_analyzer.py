
import re

from services.skill_extractor import SkillExtractor


class JobDescriptionAnalyzer:

    def __init__(self, skill_extractor: SkillExtractor):

        self.skill_extractor = skill_extractor

    def extract_experience(self, text: str):

        pattern = (
            r"\b(\d+)\s*"
            r"(?:[-–]\s*(\d+))?\s*"
            r"\+?\s*(?:years?|yrs?)\b"
        )

        matches = re.finditer(
            pattern,
            text,
            re.IGNORECASE
        )

        requirements = []

        for match in matches:

            requirements.append({
                "minimum_years": int(match.group(1)),
                "maximum_years": (
                    int(match.group(2))
                    if match.group(2)
                    else None
                ),
                "original_text": match.group(0)
            })

        return requirements

    def extract_education(self, text: str):

        qualifications = {
            "Bachelor's": (
                r"\bbachelor(?:'s|s)?\b"
                r"|\bb\.?tech\b|\bb\.?e\b"
            ),
            "Master's": (
                r"\bmaster(?:'s|s)?\b"
                r"|\bm\.?tech\b|\bmca\b"
                r"|\bm\.?sc\b"
            ),
            "PhD": r"\bph\.?d\b",
            "Diploma": r"\bdiploma\b"
        }

        return [
            degree
            for degree, pattern
            in qualifications.items()
            if re.search(
                pattern,
                text,
                re.IGNORECASE
            )
        ]

    def flatten_skills(self, result):

        return sorted({
            skill
            for skills in result[
                "categorized_skills"
            ].values()
            for skill in skills
        })

    def extract_skill_requirements(self, text):

        required = set()
        preferred = set()
        unspecified = set()

        section = "unspecified"

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            if re.match(
                r"^(preferred|nice.to.have|"
                r"desirable|bonus|optional)\b",
                line,
                re.IGNORECASE
            ):
                section = "preferred"

            elif re.match(
                r"^(required|must.have|"
                r"mandatory|requirements)\b",
                line,
                re.IGNORECASE
            ):
                section = "required"

            elif re.match(
                r"^(responsibilities|benefits|"
                r"about us|job overview)\b",
                line,
                re.IGNORECASE
            ):
                section = "unspecified"

            result = (
                self.skill_extractor
                .extract_skills(line)
            )

            skills = self.flatten_skills(result)

            if section == "preferred":
                preferred.update(skills)

            elif section == "required":
                required.update(skills)

            else:
                unspecified.update(skills)

        return {
            "required_skills": sorted(required),
            "preferred_skills": sorted(
                preferred - required
            ),
            "unspecified_skills": sorted(
                unspecified - required - preferred
            )
        }

    def analyze(self, job_title, job_description):

        text = job_description.strip()

        skills = (
            self.skill_extractor
            .extract_skills(text)
        )

        return {
            "job_title": job_title,
            "word_count": len(text.split()),
            "skills": skills,
            "skill_requirements": (
                self.extract_skill_requirements(text)
            ),
            "experience_requirements": (
                self.extract_experience(text)
            ),
            "education_mentions": (
                self.extract_education(text)
            )
        }
