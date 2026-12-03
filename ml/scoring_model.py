import re

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.tree import DecisionTreeClassifier
except Exception:
    TfidfVectorizer = None
    cosine_similarity = None
    DecisionTreeClassifier = None


class ReadinessScoringModel:
    """ML-style scoring logic with optional scikit-learn support."""

    def __init__(self):
        self.level_model = self._train_readiness_classifier()

    def normalize_skill(self, skill):
        return re.sub(r"[^a-z0-9+#]+", " ", skill.lower()).strip()

    def calculate_skill_match_score(self, user_skills, required_skills):
        user_map = {self.normalize_skill(skill): skill for skill in user_skills}
        required_map = {self.normalize_skill(skill): skill for skill in required_skills}
        matched_normalized = sorted(set(user_map) & set(required_map))
        matched_skills = [required_map[skill] for skill in matched_normalized]

        exact_score = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
        similarity_score = self._text_similarity_score(" ".join(user_skills), " ".join(required_skills))
        final_score = round((exact_score * 0.8) + (similarity_score * 0.2))

        return {
            "score": int(min(100, final_score)),
            "matched_skills": matched_skills,
            "matched_normalized": matched_normalized,
            "similarity_score": int(round(similarity_score)),
        }

    def calculate_resume_ats_score(self, parsed_resume, required_skills):
        contact = parsed_resume.get("contact", {})
        text = parsed_resume.get("raw_text", "")
        score = 0
        notes = []

        contact_score = 0
        for field in ["email", "phone", "linkedin", "github"]:
            if contact.get(field):
                contact_score += 5
        score += min(20, contact_score)

        section_score = 0
        if parsed_resume.get("skills"):
            section_score += 15
        if parsed_resume.get("education"):
            section_score += 15
        if parsed_resume.get("projects"):
            section_score += 20
        if parsed_resume.get("experience") or parsed_resume.get("certifications"):
            section_score += 10
        score += min(40, section_score)

        resume_skill_set = {self.normalize_skill(item) for item in parsed_resume.get("skills", [])}
        role_keywords = [skill for skill in required_skills if self.normalize_skill(skill) in resume_skill_set]
        keyword_score = min(20, len(role_keywords) * 4)
        score += keyword_score

        action_words = ["built", "developed", "created", "designed", "implemented", "analyzed", "deployed", "improved"]
        action_count = sum(1 for word in action_words if word in text.lower())
        action_score = min(10, action_count * 2)
        score += action_score

        word_count = len(text.split())
        length_score = 10 if 250 <= word_count <= 900 else 5 if word_count > 100 else 2
        score += length_score

        if contact_score < 10:
            notes.append("Add complete contact details.")
        if not parsed_resume.get("projects"):
            notes.append("Add project proof-of-work.")
        if keyword_score < 12:
            notes.append("Add more target-role keywords.")
        if action_score < 6:
            notes.append("Use stronger action verbs in resume bullets.")

        return {"score": int(min(100, score)), "notes": notes or ["Resume has the important ATS sections."]}

    def calculate_project_quality_score(self, projects):
        if not projects:
            return {
                "score": 25,
                "details": [],
                "suggestions": [
                    "Add at least two role-focused projects.",
                    "Explain each project with problem, tech stack, features, and result.",
                ],
            }

        details = []
        total = 0
        for project in projects:
            lower = project.lower()
            word_count = len(project.split())
            originality = 15
            depth = 15
            impact = 15
            clarity = 15

            if any(word in lower for word in ["unique", "custom", "real-time", "automation", "ai", "dashboard"]):
                originality += 10
            if any(word in lower for word in ["api", "database", "model", "authentication", "deployment", "flask", "sql"]):
                depth += 15
            if any(word in lower for word in ["users", "accuracy", "reduced", "improved", "report", "business", "student"]):
                impact += 10
            if word_count >= 28:
                clarity += 15
            elif word_count >= 15:
                clarity += 8

            score = min(100, originality + depth + impact + clarity)
            total += score
            details.append(
                {
                    "description": project,
                    "score": score,
                    "originality": min(25, originality),
                    "technical_depth": min(30, depth),
                    "real_world_impact": min(25, impact),
                    "explanation_quality": min(20, clarity),
                }
            )

        average_score = int(round(total / len(projects)))
        if average_score < 70:
            suggestions = [
                "Mention the problem statement before explaining the solution.",
                "Add tools, libraries, database, APIs, and deployment details.",
                "Write measurable outcomes such as accuracy, time saved, or users helped.",
            ]
        else:
            suggestions = ["Add GitHub links, screenshots, and deployment links to make strong projects even stronger."]

        return {"score": average_score, "details": details, "suggestions": suggestions}

    def calculate_interview_readiness_score(self, parsed_resume, skill_gap, project_result):
        skill_part = skill_gap.get("score", 0) * 0.40
        project_part = project_result.get("score", 0) * 0.30
        proof_part = 0
        if parsed_resume.get("projects"):
            proof_part += 12
        if parsed_resume.get("certifications"):
            proof_part += 8
        if parsed_resume.get("education"):
            proof_part += 5
        contact_part = 5 if parsed_resume.get("contact", {}).get("github") else 0
        return int(min(100, round(skill_part + project_part + proof_part + contact_part)))

    def calculate_final_score(self, resume_score, skill_score, project_score, interview_score):
        final_score = resume_score * 0.25 + skill_score * 0.30 + project_score * 0.25 + interview_score * 0.20
        return int(round(final_score))

    def get_readiness_level(self, final_score):
        if final_score <= 40:
            return "Not Ready"
        if final_score <= 60:
            return "Basic Ready"
        if final_score <= 80:
            return "Internship Ready"
        return "Job Ready"

    def predict_readiness_level(self, resume_score, skill_score, project_score, interview_score):
        if self.level_model:
            prediction = self.level_model.predict([[resume_score, skill_score, project_score, interview_score]])[0]
            return ["Not Ready", "Basic Ready", "Internship Ready", "Job Ready"][int(prediction)]
        final_score = self.calculate_final_score(resume_score, skill_score, project_score, interview_score)
        return self.get_readiness_level(final_score)

    def _text_similarity_score(self, first_text, second_text):
        if not first_text.strip() or not second_text.strip():
            return 0
        if TfidfVectorizer and cosine_similarity:
            vectorizer = TfidfVectorizer()
            matrix = vectorizer.fit_transform([first_text, second_text])
            return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
        first_tokens = set(first_text.lower().split())
        second_tokens = set(second_text.lower().split())
        return (len(first_tokens & second_tokens) / len(second_tokens)) * 100 if second_tokens else 0

    def _train_readiness_classifier(self):
        if not DecisionTreeClassifier:
            return None
        training_scores = [
            [20, 20, 20, 20],
            [45, 35, 40, 35],
            [55, 55, 50, 50],
            [70, 65, 68, 65],
            [82, 78, 80, 76],
            [92, 90, 88, 86],
        ]
        labels = [0, 0, 1, 2, 3, 3]
        model = DecisionTreeClassifier(max_depth=3, random_state=42)
        model.fit(training_scores, labels)
        return model
