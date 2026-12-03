# Skill Passport AI

Skill Passport AI is a beginner-friendly final internship project that checks internship or job readiness from a resume. It analyzes resume text, skills, projects, education, certifications, and a selected target role, then generates a Career Readiness Passport.

## One-Click Run on Windows

1. Open the project folder.
2. Double-click `START_ONE_CLICK.bat`.
3. Wait for the setup to finish.
4. The app opens at `http://127.0.0.1:5000`.

Keep the black terminal window open while using the app.

## Manual Run

```bash
pip install -r requirements.txt
python app.py
```

Optional AI and ML packages:

```bash
pip install -r optional-requirements.txt
```

## Optional Gemini Setup

The app works without any API key. To enable Gemini-based generated text:

1. Copy `.env.example` to `.env`.
2. Add your Gemini key:

```text
GEMINI_API_KEY=your_api_key_here
```

3. Run the app again.

## Features

- Upload PDF or DOCX resume
- Select target role
- Extract skills, education, projects, experience, certifications, and contact details
- Resume ATS score
- Skill match score
- Project quality score
- Interview readiness score
- Final career readiness score
- Readiness level: Not Ready, Basic Ready, Internship Ready, or Job Ready
- Resume improvement suggestions
- Missing skills
- Project improvement ideas
- Interview questions with simple answers
- Personalized 30-day roadmap
- Downloadable Skill Passport report
- SQLite database storage

## Multi-Agent System

- Resume Parser Agent
- Skill Gap Agent
- Project Evaluation Agent
- Resume Coach Agent
- Interview Agent
- Roadmap Agent
- Final Passport Agent

## Scoring Formula

Final Score = Resume ATS Score 25% + Skill Match Score 30% + Project Quality Score 25% + Interview Readiness Score 20%

Readiness levels:

- 0-40: Not Ready
- 41-60: Basic Ready
- 61-80: Internship Ready
- 81-100: Job Ready

## Folder Structure

```text
skill-passport-ai/
  app.py
  config.py
  requirements.txt
  optional-requirements.txt
  START_ONE_CLICK.bat
  README.md
  agents/
  ml/
  database/
  static/
  templates/
  uploads/
  reports/
```

## Notes for Students

This project is intentionally simple and readable. The optional scikit-learn integration is used when installed. If it is not available, the app uses simple ML-style scoring logic. Gemini is also optional; without an API key, the app uses template-based responses.
