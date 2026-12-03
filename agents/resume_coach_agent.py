from agents.generative_ai import GenerativeAIHelper


class ResumeCoachAgent:
    """Creates resume suggestions and stronger sample bullet rewrites."""

    def __init__(self):
        self.ai = GenerativeAIHelper()

    def generate(self, parsed_resume, skill_gap, resume_score):
        suggestions = []
        contact = parsed_resume.get("contact", {})

        if not contact.get("email") or not contact.get("phone"):
            suggestions.append("Add a clear email address and phone number at the top of the resume.")
        if not contact.get("github"):
            suggestions.append("Add a GitHub profile with pinned projects related to the target role.")
        if not contact.get("linkedin"):
            suggestions.append("Add a LinkedIn profile URL to improve recruiter trust.")
        if len(parsed_resume.get("skills", [])) < 6:
            suggestions.append("Add a dedicated skills section with programming, tools, databases, and libraries.")
        if not parsed_resume.get("projects"):
            suggestions.append("Add at least two project descriptions with problem, tech stack, features, and outcome.")
        if skill_gap.get("missing_skills"):
            suggestions.append("Add proof of missing role skills after learning them: " + ", ".join(skill_gap["missing_skills"][:4]) + ".")
        if resume_score["score"] < 70:
            suggestions.append("Use action verbs and measurable outcomes in bullet points to improve ATS quality.")
        if not suggestions:
            suggestions.append("Your resume has the main sections. Improve it further with metrics, links, and role-specific keywords.")

        rewritten_bullets = self._rewrite_bullets(parsed_resume)
        fallback_notes = "\n".join(f"- {item}" for item in suggestions)
        prompt = f"""
        Act as a friendly resume coach for a beginner student.
        Target role: {skill_gap['target_role']}
        Extracted skills: {', '.join(parsed_resume.get('skills', []))}
        Missing skills: {', '.join(skill_gap.get('missing_skills', []))}
        Give 5 short resume improvement suggestions in simple language.
        """
        ai_notes = self.ai.generate(prompt, fallback_notes)
        return {"suggestions": suggestions, "rewritten_bullets": rewritten_bullets, "ai_notes": ai_notes}

    def _rewrite_bullets(self, parsed_resume):
        weak_bullets = parsed_resume.get("weak_bullets", [])
        skills = parsed_resume.get("skills", [])
        main_skill = skills[0] if skills else "Python"
        rewrites = []
        for bullet in weak_bullets[:3]:
            rewrites.append({
                "before": bullet,
                "after": f"Built and improved a feature using {main_skill}, documented the workflow, and explained the result clearly for users.",
            })
        if not rewrites:
            rewrites.append({
                "before": "Created a project using Python.",
                "after": f"Developed a role-focused project using {main_skill}, added clear documentation, and presented the problem, solution, and outcome.",
            })
        return rewrites
