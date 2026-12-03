# Skill Passport AI - Project Documentation

Skill Passport AI is a career-readiness and proof-of-work evaluation system designed to check job or internship readiness from a candidate's resume. It extracts text from PDF and DOCX files, compares the applicant's skills against predefined role profiles, evaluates their projects, scores their interview preparation level, and produces a comprehensive career readiness passport.

The application is built using **Python (Flask)**, **SQLite**, and custom modular Python agents. It offers optional integrations with **scikit-learn** for ML-based scoring/classification and **Google Gemini** for generative AI enhancements.

---

## 1. Project Directory Structure

Here is a breakdown of the repository's files and folders:

```text
skill-passport-ai/
├── .env.example                # Template for environment variables (Gemini API Key, Secret Key)
├── README.md                   # Setup guide and high-level project summary
├── START_ONE_CLICK.bat         # One-click Windows batch script for setup and launch
├── app.py                      # Main Flask application and multi-agent orchestrator
├── config.py                   # Centralized configuration (directories, API keys, file restrictions)
├── requirements.txt            # Core dependencies (Flask, PyPDF2, python-docx, python-dotenv)
├── optional-requirements.txt   # Optional dependencies (scikit-learn, google-generativeai)
├── agents/                     # Modular agents representing different steps in the analysis pipeline
│   ├── __init__.py
│   ├── final_passport_agent.py # Combines all metrics to generate the final passport and report
│   ├── generative_ai.py       # Wrapper for the Google Gemini API with static text fallback
│   ├── interview_agent.py     # Generates customized technical and behavioral interview questions
│   ├── project_evaluation_agent.py # Analyzes and rates project descriptions
│   ├── resume_coach_agent.py   # Offers structural resume feedback and bullet rewrites
│   ├── resume_parser_agent.py   # Extracts raw text and cleans key sections (experience, education)
│   ├── roadmap_agent.py        # Generates a customized 30-day learning and preparation schedule
│   └── skill_gap_agent.py      # Computes skill matching metrics and identifies gap areas
├── database/                   # SQLite database storage module
│   ├── __init__.py
│   ├── database.py             # SQLite helper functions (init_db, save_analysis, get_analysis)
│   └── skill_passport.db       # Created at runtime (holds analysis records and scores)
├── ml/                         # Machine learning datasets and scoring configurations
│   ├── __init__.py
│   ├── role_skills.json        # Database of target roles, required skills, and starter projects
│   └── scoring_model.py        # Algorithmic and ML scoring functions (Cosine Similarity, Decision Trees)
├── reports/                    # Directory where final text reports are saved at runtime
├── static/                     # Frontend static assets
│   ├── css/
│   │   └── style.css           # Custom CSS implementing glassmorphism and modern UI elements
│   └── js/
│       └── script.js           # Frontend interactions (file uploads, dynamic progress bars)
├── templates/                  # Jinja2 HTML templates
│   ├── base.html               # Base layout template containing header and footer
│   ├── index.html              # Landing homepage displaying capabilities and supported roles
│   ├── analyze.html            # File upload and role selection form
│   ├── result.html             # Main dashboard displaying scores, roadmaps, and suggestions
│   └── about.html              # Informative about page for the project
└── uploads/                    # Directory for temporary storage of uploaded resumes
```

---

## 2. System Architecture & Core Execution Flow

The system coordinates several specialized agents in sequence using `app.py` as the central orchestrator:

```mermaid
graph TD
    User([User]) -->|Uploads Resume + Selects Role| AppPy[app.py Orchestrator]
    AppPy -->|File Path| ResumeParser[ResumeParserAgent]
    ResumeParser -->|Cleaned Text & Sections| AppPy
    AppPy -->|Extracted Skills| SkillGap[SkillGapAgent]
    SkillGap -->|Matched & Missing Skills| AppPy
    AppPy -->|Extracted Projects| ProjectEval[ProjectEvaluationAgent]
    ProjectEval -->|Project Quality Scores & Suggestions| AppPy
    
    %% Parallel calculations & generation
    AppPy -->|Calculates ATS & Interview Scores| ScoringModel[ReadinessScoringModel]
    ScoringModel -->|Scores & Readiness Level| AppPy
    AppPy -->|Parsed Resume + Gap Data| ResumeCoach[ResumeCoachAgent]
    AppPy -->|Parsed Resume + Gap Data + Scores| InterviewAgent[InterviewAgent]
    AppPy -->|Missing Skills + Project Score| RoadmapAgent[RoadmapAgent]
    
    %% Optional Gemini enhancements
    ResumeCoach -.->|Generates feedback| Gemini[GenerativeAIHelper]
    InterviewAgent -.->|Generates questions| Gemini
    RoadmapAgent -.->|Tailors roadmap| Gemini
    
    %% Final consolidation
    ResumeCoach -->|Suggestions & Rewrites| AppPy
    InterviewAgent -->|QA Pack & Notes| AppPy
    RoadmapAgent -->|30-Day Plan| AppPy
    
    AppPy -->|Consolidated Outputs| FinalPassport[FinalPassportAgent]
    FinalPassport -->|Structured Passport JSON| AppPy
    FinalPassport -->|Text Report File| ReportDir[reports/ folder]
    
    AppPy -->|Saves Analysis| SQLite[(SQLite Database)]
    AppPy -->|Redirects with Analysis ID| ResultPage[result.html Dashboard]
```

### Execution Steps
1. **Upload & Form Input**: The user uploads a resume (`.pdf` or `.docx`) and selects a target role.
2. **Resume Parsing**: `ResumeParserAgent` extracts raw text, detects contact info (email, phone, LinkedIn, GitHub), and identifies sections like projects, skills, education, and certifications.
3. **Skill Gap Analysis**: `SkillGapAgent` checks the extracted skills against the target role's profile.
4. **Project Evaluation**: `ProjectEvaluationAgent` evaluates project depth based on descriptions.
5. **Scoring Calculations**: `ReadinessScoringModel` computes distinct sub-scores and uses them to determine the readiness level.
6. **Coaching & Roadmap Generation**: Custom agents create personalized suggestions, interview questions, and a 30-day preparation schedule. If a Gemini API key is configured, these text blocks are enhanced using LLM prompts; otherwise, template-based rules are applied.
7. **Report Creation & Storage**: `FinalPassportAgent` builds the final passport object and writes a text report (`Career Proof_<Name>_<Timestamp>.txt`). The analysis is saved to SQLite, and the user is redirected to the dashboard.

---

## 3. Modular Agent Descriptions

### `ResumeParserAgent`
* **File**: `agents/resume_parser_agent.py`
* **Purpose**: Performs text extraction and regex-based structured parsing.
* **Key Methods**:
  * `parse(file_path)`: Entry point. Translates file formats and extracts sections.
  * `extract_text(file_path)`: Uses `PyPDF2` (for PDF) or `python-docx` (for DOCX) to extract plaintext.
  * `_extract_skills(text)`: Matches words in the resume against a large, dynamic library of known skills.
  * `_collect_section_lines(text, headers)`: Scans the resume for header keywords to capture relevant context lines.
  * `_extract_weak_bullets(text)`: Detects weak verbs starting bullets (e.g. *"worked on"*, *"responsible for"*).

### `SkillGapAgent`
* **File**: `agents/skill_gap_agent.py`
* **Purpose**: Compares the user's extracted skills against the target role's requirements.
* **Key Methods**:
  * `analyze(user_skills, target_role)`: Returns matched skills, missing skills, skill match score, and recommendations.

### `ProjectEvaluationAgent`
* **File**: `agents/project_evaluation_agent.py`
* **Purpose**: Evaluates candidate projects based on textual descriptions. It wraps the project evaluation function from `ReadinessScoringModel`.

### `ResumeCoachAgent`
* **File**: `agents/resume_coach_agent.py`
* **Purpose**: Evaluates resume formatting and details, providing improvement suggestions and bullet rewrites.
* **Key Methods**:
  * `generate(parsed_resume, skill_gap, resume_score)`: Checks for contact details, GitHub links, and project descriptions, then drafts 5 specific improvements.
  * `_rewrite_bullets(parsed_resume)`: Takes weak bullets and returns strong action-oriented rewrites incorporating the candidate's core skills.

### `InterviewAgent`
* **File**: `agents/interview_agent.py`
* **Purpose**: Formulates target questions and answers for viva or technical interviews.
* **Key Methods**:
  * `generate(...)`: Compiles up to 10 questions covering matched skills, missing skills (concept-focused questions), best projects, and generic soft skills.

### `RoadmapAgent`
* **File**: `agents/roadmap_agent.py`
* **Purpose**: Establishes a 30-day, day-by-day learning schedule.
* **Key Methods**:
  * `generate(...)`: Loops through 30 days, mapping each day to basic learning (Days 1-7), practice tasks (Days 8-14), integration projects (Days 15-21), interview revision (Days 22-27), and resume/GitHub profile polishing (Days 28-30).

### `FinalPassportAgent`
* **File**: `agents/final_passport_agent.py`
* **Purpose**: Consolidates all individual agent responses into a final JSON structure and outputs a plaintext report.
* **Key Methods**:
  * `create(...)`: Aggregates the parsed resume, scores, strengths, weaknesses, roadmap, and coaching packages.
  * `create_text_report(passport)`: Generates the downloadable text report showing scores, missing skills, and roadmaps.

---

## 4. Scoring Formulas & Machine Learning Logic

Scoring is handled inside `ml/scoring_model.py`. The model is built to be resilient, functioning in standard mode using rule-based calculations, or in ML mode if `scikit-learn` is installed.

### A. Final Score Calculation
The final career readiness score is a weighted average of four sub-scores:
$$\text{Final Score} = (\text{Resume ATS} \times 0.25) + (\text{Skill Match} \times 0.30) + (\text{Project Quality} \times 0.25) + (\text{Interview Readiness} \times 0.20)$$

Based on the final score, candidates are assigned a **Readiness Level**:
* **0 - 40**: `Not Ready`
* **41 - 60**: `Basic Ready`
* **61 - 80**: `Internship Ready`
* **81 - 100**: `Job Ready`

---

### B. Sub-Score Breakdown

#### 1. Resume ATS Score (Weight: 25%)
The score starts at 0 and adds points based on the presence of key sections:
* **Contact Details**: +5 points for each present field (Email, Phone, LinkedIn, GitHub), capped at **20 points**.
* **Sections Present**: +15 for Skills, +15 for Education, +20 for Projects, and +10 for Experience/Certifications, capped at **40 points**.
* **Role Keywords**: +4 points per target skill matched in the resume, capped at **20 points**.
* **Action Verbs**: +2 points for each occurrence of action verbs (e.g. *built*, *developed*, *designed*), capped at **10 points**.
* **Resume Length**: **10 points** if the word count is between 250 and 900 words; **5 points** if above 100 words; otherwise **2 points**.

#### 2. Skill Match Score (Weight: 30%)
Calculates the exact matches against required role skills and text similarity:
* **Exact Score**: $\frac{\text{Count of Matched Skills}}{\text{Total Required Skills}} \times 100$
* **Similarity Score**:
  * **ML Mode**: Uses a `TfidfVectorizer` to compute the **Cosine Similarity** between the user's skills list and the role's required skills list.
  * **Fallback Mode**: Calculates word overlap ratio.
* **Combined Skill Match Score**: $(0.8 \times \text{Exact Score}) + (0.2 \times \text{Similarity Score})$

#### 3. Project Quality Score (Weight: 25%)
If no projects are listed, a default score of 25 is assigned. Otherwise, it scores each project description across four axes (max 25 points each, capped at 100 per project):
* **Originality (Base: 15)**: Adds +10 if descriptive words like *unique*, *real-time*, *automation*, or *ai* are present.
* **Technical Depth (Base: 15)**: Adds +15 if technical terms like *database*, *api*, *authentication*, or *model* are present.
* **Real-World Impact (Base: 15)**: Adds +10 if outcomes like *users*, *accuracy*, *reduced*, or *improved* are mentioned.
* **Explanation Clarity (Base: 0)**: Adds +15 if word count $\ge 28$ words; adds +8 if word count $\ge 15$ words; otherwise +0.
* The final project score is the **average** score of all evaluated projects.

#### 4. Interview Readiness Score (Weight: 20%)
Combines the candidate's skills, projects, and credentials:
$$\text{Score} = (\text{Skill Match Score} \times 0.40) + (\text{Project Score} \times 0.30) + \text{Proof Part} + \text{Contact Part}$$
* **Proof Part**: Adds +12 if projects are present, +8 if certifications are present, and +5 if education is present.
* **Contact Part**: Adds +5 if a GitHub link is present.

---

### C. Decision Tree Readiness Classifier
If `scikit-learn` is installed:
* At application startup, a `DecisionTreeClassifier(max_depth=3)` is trained on a small, mock dataset of sub-score vectors and corresponding readiness labels.
* Instead of mapping the final weighted score directly to a label, the model predicts the readiness level by passing the vector `[[resume_score, skill_score, project_score, interview_score]]` through the decision tree.
* If `scikit-learn` is missing, the system falls back to the static weighted range boundaries.

---

## 5. Third-Party Integrations & Fallback Mechanics

### Google Gemini API Integration (`GenerativeAIHelper`)
The helper script `agents/generative_ai.py` allows the app to run seamlessly with or without API access.

* **API Key Configured**: The helper initializes the `google.generativeai` client and calls the `gemini-1.5-flash` model. It generates contextual answers for:
  * **Resume Coach**: Writing customized resume critique comments.
  * **Interview Prep**: Building custom technical Q&As.
  * **Roadmap**: Tailoring learning targets.
* **API Key Missing**: The helper returns the predefined `fallback_text` generated by the corresponding agent using rules and static templates.

---

## 6. Database Storage & Persistence

The application database is SQLite (`database/skill_passport.db`). The table is defined as:

```sql
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_name TEXT NOT NULL,
    target_role TEXT NOT NULL,
    extracted_skills TEXT NOT NULL,       -- JSON string of skill list
    scores_json TEXT NOT NULL,            -- JSON string of individual sub-scores
    suggestions_json TEXT NOT NULL,       -- JSON string of feedback categories
    passport_json TEXT NOT NULL,          -- Full consolidated passport data
    report_path TEXT NOT NULL,            -- Path to the saved report on disk
    created_at TEXT NOT NULL              -- Timestamp of analysis
);
```

* **`init_db(database_path)`**: Initializes the database and table schema on application startup.
* **`save_analysis(...)`**: Saves the output.
* **`get_analysis(database_path, analysis_id)`**: Retrieves a specific analysis to populate the results page.

---

## 7. How to Add a New Target Role

To add support for a new career path, update the JSON file located at `ml/role_skills.json`.

```json
  "Cloud Engineer Intern": {
    "summary": "Deploys and manages applications on cloud platforms.",
    "required_skills": ["AWS", "Linux", "Networking", "Docker", "Cloud Storage", "IAM", "Git"],
    "nice_to_have": ["Terraform", "Azure", "GCP", "Kubernetes"],
    "starter_projects": ["Static Website on AWS", "Cloud File Storage", "Virtual Server Deployment"]
  }
```

Once added:
1. The dropdown on the upload page will automatically list the new role.
2. The `ResumeParserAgent` will parse for the new skills.
3. The `SkillGapAgent` will use these requirements to evaluate resumes.
4. The `RoadmapAgent` will use the starter projects and required skills for guidance.
