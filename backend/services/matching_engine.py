
import re
import numpy as np

import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.skill_normalizer import normalize_skills


class MatchingEngine:

    def __init__(self):

        self.model = None
        self.mode = ("lexical" if os.getenv("TALENTIQ_PUBLIC_DEMO") == "1"
                     else os.getenv("MATCH_MODE", "lexical"))

    def chunk_text(self, text, chunk_size=150, overlap=30):

        words = text.split()

        if not words:
            return []

        chunks = []

        step = chunk_size - overlap

        for start in range(0, len(words), step):

            chunk = words[start:start + chunk_size]

            chunks.append(" ".join(chunk))

            if start + chunk_size >= len(words):
                break

        return chunks

    def calculate_semantic_similarity(
        self,
        resume_text,
        job_description
    ):

        # Remove common contact identifiers
        resume_text = re.sub(
            r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
            "",
            resume_text
        )

        resume_chunks = self.chunk_text(resume_text)

        job_chunks = self.chunk_text(job_description)

        if not resume_chunks or not job_chunks:
            return 0.0

        if self.mode == "lexical":
            try:
                vectors = TfidfVectorizer().fit_transform(job_chunks + resume_chunks)
                scores = cosine_similarity(vectors[:len(job_chunks)], vectors[len(job_chunks):])
                return round(float(scores.max(axis=1).mean()) * 100, 2)
            except ValueError:
                return 0.0
        if self.model is None:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        resume_embeddings = self.model.encode(
            resume_chunks,
            normalize_embeddings=True
        )

        job_embeddings = self.model.encode(
            job_chunks,
            normalize_embeddings=True
        )

        similarities = cosine_similarity(
            job_embeddings,
            resume_embeddings
        )

        best_matches = np.max(
            similarities,
            axis=1
        )

        score = float(np.mean(best_matches))

        return round(
            max(0.0, min(1.0, score)) * 100,
            2
        )

    def flatten_skills(self, skill_data):

        return {
            skill
            for skills in skill_data[
                "categorized_skills"
            ].values()
            for skill in skills
        }

    def calculate_skill_coverage(
        self,
        resume_skills,
        job_skills
    ):

        resume_set = normalize_skills(resume_skills)

        job_set = normalize_skills(job_skills)

        matched = resume_set & job_set

        missing = job_set - resume_set

        coverage = (
            len(matched) / len(job_set) * 100
            if job_set
            else None
        )

        return {
            "coverage": (
                round(coverage, 2)
                if coverage is not None
                else None
            ),
            "matched_skills": sorted(matched),
            "not_detected_skills": sorted(missing),
            "total_job_skills": len(job_set),
            "total_matched_skills": len(matched)
        }

    def match(
        self,
        resume_data,
        job_data,
        job_description
    ):

        semantic_score = (
            self.calculate_semantic_similarity(
                resume_data["extracted_text"],
                job_description
            )
        )

        resume_skills = self.flatten_skills(
            resume_data["skills"]
        )

        requirements = job_data["skill_requirements"]

        required_coverage = (
            self.calculate_skill_coverage(
                resume_skills,
                requirements["required_skills"]
            )
        )

        preferred_coverage = (
            self.calculate_skill_coverage(
                resume_skills,
                requirements["preferred_skills"]
            )
        )

        all_job_skills = self.flatten_skills(
            job_data["skills"]
        )

        overall_coverage = (
            self.calculate_skill_coverage(
                resume_skills,
                all_job_skills
            )
        )

        return {
            "job_title": job_data["job_title"],
            "semantic_similarity": semantic_score,
            "required_skill_coverage": required_coverage,
            "preferred_skill_coverage": preferred_coverage,
            "overall_skill_coverage": overall_coverage,
            "model": "tfidf-lexical" if self.mode == "lexical" else "all-MiniLM-L6-v2"
        }
