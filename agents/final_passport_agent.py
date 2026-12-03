class FinalPassportAgent:
    """Combines all agent outputs into the final Skill Passport."""

    def __init__(self, scoring_model):
        self.scoring_model = scoring_model

    def create(self, parsed_resume, target_role, skill_gap, project_result, resume_score, resume_coach, interview_score, interview_pack, roadmap):
        final_score = self.scoring_model.calculate_final_score(
            resume_score["score"], skill_gap["score"], project_result["score"], interview_score
        )
        readiness_level = self.scoring_model.get_readiness_level(final_score)
        ml_predicted_level = self.scoring_model.predict_readiness_level(
            resume_score["score"], skill_gap["score"], project_result["score"], interview_score
        )
        strengths = self._build_strengths(parsed_resume, skill_gap, project_result)
        weaknesses = self._build_weaknesses(skill_gap, project_result, resume_score)

        return {
            "student_summary": {
                "name": parsed_resume.get("name", "Student"),
                "email": parsed_resume.get("contact", {}).get("email", ""),
                "phone": parsed_resume.get("contact", {}).get("phone", ""),
                "github": parsed_resume.get("contact", {}).get("github", ""),
                "linkedin": parsed_resume.get("contact", {}).get("linkedin", ""),
            },
            "target_role": target_role,
            "extracted_skills": parsed_resume.get("skills", []),
            "education": parsed_resume.get("education", []),
            "projects": parsed_resume.get("projects", []),
            "certifications": parsed_resume.get("certifications", []),
            "missing_skills": skill_gap.get("missing_skills", []),
            "matched_skills": skill_gap.get("matched_skills", []),
            "scores": {
                "resume_ats": resume_score["score"],
                "skill_match": skill_gap["score"],
                "project_quality": project_result["score"],
                "interview_readiness": interview_score,
                "final_readiness": final_score,
            },
            "readiness_level": readiness_level,
            "ml_predicted_level": ml_predicted_level,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "resume_suggestions": resume_coach["suggestions"],
            "resume_rewrites": resume_coach["rewritten_bullets"],
            "project_feedback": project_result,
            "interview_questions": interview_pack["questions"],
            "roadmap": roadmap,
            "agent_notes": {
                "resume_coach": resume_coach.get("ai_notes", ""),
                "interview": interview_pack.get("ai_notes", ""),
                "roadmap": roadmap.get("ai_notes", ""),
            },
        }

    def create_text_report(self, passport):
        scores = passport["scores"]
        lines = [
            "SKILL PASSPORT AI REPORT",
            "=" * 28,
            "",
            f"Student Name: {passport['student_summary']['name']}",
            f"Target Role: {passport['target_role']}",
            f"Readiness Level: {passport['readiness_level']}",
            f"Final Readiness Score: {scores['final_readiness']}/100",
            "",
            "SCORES",
            f"Resume ATS Score: {scores['resume_ats']}/100",
            f"Skill Match Score: {scores['skill_match']}/100",
            f"Project Quality Score: {scores['project_quality']}/100",
            f"Interview Readiness Score: {scores['interview_readiness']}/100",
            "",
            "EXTRACTED SKILLS",
            ", ".join(passport["extracted_skills"]) or "No clear skills found.",
            "",
            "MISSING SKILLS",
            ", ".join(passport["missing_skills"]) or "No critical missing skills found.",
            "",
            "STRENGTHS",
        ]
        lines.extend([f"- {item}" for item in passport["strengths"]])
        lines.extend(["", "WEAKNESSES"])
        lines.extend([f"- {item}" for item in passport["weaknesses"]])
        lines.extend(["", "RESUME SUGGESTIONS"])
        lines.extend([f"- {item}" for item in passport["resume_suggestions"]])
        lines.extend(["", "INTERVIEW QUESTIONS"])
        for item in passport["interview_questions"]:
            lines.append(f"Q: {item['question']}")
            lines.append(f"A: {item['answer']}")
            lines.append("")
        lines.append("30-DAY ROADMAP")
        for day in passport["roadmap"]["days"]:
            lines.append(f"Day {day['day']}: {day['task']} Outcome: {day['outcome']}")
        return "\n".join(lines)

    def _build_strengths(self, parsed_resume, skill_gap, project_result):
        strengths = []
        if skill_gap.get("matched_skills"):
            strengths.append("Matches important role skills: " + ", ".join(skill_gap["matched_skills"][:5]))
        if parsed_resume.get("projects"):
            strengths.append("Includes project proof-of-work that can be discussed in interviews.")
        if parsed_resume.get("contact", {}).get("github"):
            strengths.append("GitHub profile is available for project verification.")
        if project_result.get("score", 0) >= 70:
            strengths.append("Projects show useful technical depth and explanation quality.")
        return strengths or ["Shows a starting foundation that can be improved with focused practice."]

    def _build_weaknesses(self, skill_gap, project_result, resume_score):
        weaknesses = []
        if skill_gap.get("missing_skills"):
            weaknesses.append("Missing required skills: " + ", ".join(skill_gap["missing_skills"][:5]))
        if project_result.get("score", 0) < 60:
            weaknesses.append("Projects need clearer problem statements, tech stack details, and measurable outcomes.")
        if resume_score.get("score", 0) < 70:
            weaknesses.append("Resume needs stronger ATS keywords, links, and action-oriented bullet points.")
        return weaknesses or ["No major weakness found. Keep improving depth and proof-of-work."]
