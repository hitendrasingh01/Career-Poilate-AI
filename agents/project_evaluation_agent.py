class ProjectEvaluationAgent:
    """Scores projects by originality, technical depth, impact, and clarity."""

    def __init__(self, scoring_model):
        self.scoring_model = scoring_model

    def evaluate(self, projects):
        return self.scoring_model.calculate_project_quality_score(projects)
