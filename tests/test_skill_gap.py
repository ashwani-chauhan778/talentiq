from services.skill_gap_analyzer import SkillGapAnalyzer


def analyze(resume=(), required=(), preferred=(), unspecified=()):
    return SkillGapAnalyzer().analyze(
        {"skills": {"categorized_skills": {"Technical": resume}}},
        {"job_title": "Engineer", "skill_requirements": {
            "required_skills": required, "preferred_skills": preferred,
            "unspecified_skills": unspecified,
        }},
    )


def test_all_required_present():
    assert analyze(("Python",), ("python",), ("Docker",))["summary"]["high_priority_gaps"] == 0


def test_no_matching_skills():
    assert analyze(("Python",), ("Docker",))["summary"]["skill_coverage"] == 0


def test_no_recognizable_job_skills():
    assert analyze()["summary"]["skill_coverage"] is None


def test_unknown_resource_has_no_invented_duration():
    result = analyze(required=("unlisted skill",))
    assert result["learning_recommendations"][0]["estimated_hours"] is None
    assert result["learning_plan"]["estimated_days"] is None


def test_aliases_count_once():
    result = analyze(("ReactJS", "React"), ("react.js", "React"))
    assert result["summary"]["total_job_skills"] == 1
    assert result["matched_skills"] == ["react"]


def test_required_takes_priority():
    result = analyze(required=("Python",), preferred=("python",), unspecified=("Python",))
    assert result["skill_gaps"] == {"required": ["python"], "preferred": [], "unspecified": []}
