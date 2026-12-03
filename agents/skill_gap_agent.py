class SkillGapAgent:
    """Compares extracted resume skills with the selected role requirements."""

    def __init__(self, role_skills, scoring_model):
        self.role_skills = role_skills
        self.scoring_model = scoring_model

    def analyze(self, user_skills, target_role):
        profile = self.role_skills[target_role]
        required_skills = profile.get("required_skills", [])
        nice_to_have = profile.get("nice_to_have", [])
        score_data = self.scoring_model.calculate_skill_match_score(user_skills, required_skills)
        missing_skills = [
            skill for skill in required_skills
            if self.scoring_model.normalize_skill(skill) not in score_data["matched_normalized"]
        ]
        recommendations = [f"Practice {skill} with one small project or mini assignment." for skill in missing_skills[:5]]
        if not recommendations:
            recommendations.append("Improve depth by adding tests, documentation, and deployment links to your projects.")
        return {
            "target_role": target_role,
            "required_skills": required_skills,
            "nice_to_have": nice_to_have,
            "matched_skills": score_data["matched_skills"],
            "missing_skills": missing_skills,
            "score": score_data["score"],
            "similarity_score": score_data["similarity_score"],
            "recommendations": recommendations,
            "role_summary": profile.get("summary", ""),
        }
