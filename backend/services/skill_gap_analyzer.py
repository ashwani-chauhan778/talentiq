
import math

from utils.learning_resources import LEARNING_RESOURCES
from utils.skill_normalizer import normalize_skills


class SkillGapAnalyzer:

    PRIORITY_ORDER = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    def get_recommendation(self, skill, priority):

        resource = LEARNING_RESOURCES.get(skill)

        if resource is None:

            return {
                "skill": skill,
                "priority": priority,
                "difficulty": "Unknown",
                "estimated_hours": None,
                "topics": [
                    f"Fundamentals of {skill}",
                    f"Practical applications of {skill}"
                ],
                "resource": None,
                "project": (
                    f"Build a small practical project "
                    f"using {skill}"
                )
            }

        return {
            "skill": skill,
            "priority": priority,
            **resource
        }

    def analyze(self, resume_data, job_data):

        resume_skills = normalize_skills({
            skill
            for skills in resume_data["skills"][
                "categorized_skills"
            ].values()
            for skill in skills
        })

        requirements = job_data["skill_requirements"]

        required = normalize_skills(
            requirements["required_skills"]
        )

        preferred = normalize_skills(
            requirements["preferred_skills"]
        ) - required

        unspecified = normalize_skills(
            requirements["unspecified_skills"]
        ) - required - preferred

        missing_required = required - resume_skills

        missing_preferred = preferred - resume_skills

        missing_unspecified = unspecified - resume_skills

        recommendations = []

        for skill in sorted(missing_required):

            recommendations.append(
                self.get_recommendation(skill, "High")
            )

        for skill in sorted(missing_preferred):

            recommendations.append(
                self.get_recommendation(skill, "Medium")
            )

        for skill in sorted(missing_unspecified):

            recommendations.append(
                self.get_recommendation(skill, "Low")
            )

        recommendations.sort(
            key=lambda item: self.PRIORITY_ORDER[
                item["priority"]
            ]
        )

        total_hours = sum(
            item["estimated_hours"]
            for item in recommendations
            if item["estimated_hours"] is not None
        )

        unknown_estimates = sum(
            item["estimated_hours"] is None
            for item in recommendations
        )

        all_job_skills = (
            required | preferred | unspecified
        )

        matched_skills = (
            resume_skills & all_job_skills
        )

        coverage = (
            len(matched_skills) / len(all_job_skills) * 100
            if all_job_skills
            else None
        )

        return {
            "job_title": job_data["job_title"],

            "summary": {
                "total_job_skills": len(all_job_skills),
                "matched_skills": len(matched_skills),
                "total_skill_gaps": len(recommendations),
                "skill_coverage": (
                    round(coverage, 2)
                    if coverage is not None
                    else None
                ),
                "high_priority_gaps": len(missing_required),
                "medium_priority_gaps": len(missing_preferred),
                "low_priority_gaps": len(missing_unspecified)
            },

            "matched_skills": sorted(matched_skills),

            "skill_gaps": {
                "required": sorted(missing_required),
                "preferred": sorted(missing_preferred),
                "unspecified": sorted(missing_unspecified)
            },

            "learning_recommendations": recommendations,

            "learning_plan": {
                "estimated_known_hours": total_hours,
                "hours_per_day": 2,
                "estimated_days": (
                    math.ceil(total_hours / 2)
                    if unknown_estimates == 0
                    else None
                ),
                "skills_without_estimates": unknown_estimates
            },

            "resume_recommendations": [
                (
                    f"Review whether you have genuine "
                    f"experience with {skill}. If so, "
                    f"include supporting project evidence. "
                    f"Otherwise, learn and practice it."
                )
                for skill in sorted(
                    missing_required | missing_preferred
                )
            ]
        }
