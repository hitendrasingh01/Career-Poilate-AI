from agents.generative_ai import GenerativeAIHelper


class InterviewAgent:
    """Generates simple viva and interview questions from skills and projects."""

    def __init__(self):
        self.ai = GenerativeAIHelper()

    def generate(self, parsed_resume, skill_gap, project_result, interview_score):
        questions = []
        skills = parsed_resume.get("skills", [])[:5]
        missing_skills = skill_gap.get("missing_skills", [])[:3]

        for skill in skills:
            questions.append({
                "question": f"How have you used {skill} in a project or assignment?",
                "answer": f"Explain the problem, where {skill} was used, and what result you achieved. Keep the answer practical and example based.",
            })
        for skill in missing_skills:
            questions.append({
                "question": f"What is the basic purpose of {skill} for a {skill_gap['target_role']}?",
                "answer": f"Give a simple definition of {skill}, then mention one small task where you can practice it.",
            })
        if parsed_resume.get("projects"):
            questions.append({
                "question": "Explain your best project from problem statement to final output.",
                "answer": "Start with the problem, then describe the tech stack, important features, challenges, and what you learned.",
            })
        questions.extend([
            {
                "question": "Tell me about yourself as a beginner developer.",
                "answer": "Mention your education, key skills, one strong project, and the target role you are preparing for.",
            },
            {
                "question": "What will you improve in the next 30 days?",
                "answer": "Name two missing skills, one project improvement, and one interview preparation habit.",
            },
        ])

        fallback_notes = "Practice answers using the STAR method: Situation, Task, Action, Result."
        prompt = f"""
        Generate 5 beginner-friendly interview questions with short expected answers.
        Role: {skill_gap['target_role']}
        Skills: {', '.join(parsed_resume.get('skills', []))}
        Missing skills: {', '.join(skill_gap.get('missing_skills', []))}
        Interview readiness score: {interview_score}
        """
        ai_notes = self.ai.generate(prompt, fallback_notes)
        return {"score": interview_score, "questions": questions[:10], "ai_notes": ai_notes}
