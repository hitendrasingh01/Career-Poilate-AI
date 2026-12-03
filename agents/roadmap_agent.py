from agents.generative_ai import GenerativeAIHelper


class RoadmapAgent:
    """Creates a simple 30-day improvement plan from weak areas."""

    def __init__(self):
        self.ai = GenerativeAIHelper()

    def generate(self, target_role, missing_skills, project_result):
        focus_skills = missing_skills[:5] or ["project documentation", "interview practice", "GitHub portfolio"]
        roadmap = []
        for day in range(1, 31):
            focus = focus_skills[(day - 1) % len(focus_skills)]
            if day <= 7:
                task = f"Learn the basics of {focus} and write short notes."
                outcome = "Understand important terms and one beginner example."
            elif day <= 14:
                task = f"Build a small practice task using {focus}."
                outcome = "Create proof that can be shown in your GitHub profile."
            elif day <= 21:
                task = f"Add {focus} to a role-focused mini project."
                outcome = "Improve project depth and explain the feature clearly."
            elif day <= 27:
                task = f"Prepare interview answers and revise concepts for {focus}."
                outcome = "Answer practical viva questions with confidence."
            else:
                task = "Polish resume, GitHub README files, and final portfolio presentation."
                outcome = "Create a cleaner proof-of-work profile for applications."
            roadmap.append({"day": day, "focus": focus, "task": task, "outcome": outcome})

        fallback_notes = f"Focus on {', '.join(focus_skills)} and improve one project every week."
        prompt = f"""
        Create a short 30-day roadmap for a beginner preparing for {target_role}.
        Weak skills: {', '.join(focus_skills)}
        Project score: {project_result.get('score', 0)}
        Keep it simple and practical.
        """
        ai_notes = self.ai.generate(prompt, fallback_notes)
        return {"focus_skills": focus_skills, "days": roadmap, "ai_notes": ai_notes}
