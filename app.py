import json
import os
import uuid
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, send_file, url_for
from werkzeug.utils import secure_filename

load_dotenv()

from agents.final_passport_agent import FinalPassportAgent
from agents.interview_agent import InterviewAgent
from agents.project_evaluation_agent import ProjectEvaluationAgent
from agents.resume_coach_agent import ResumeCoachAgent
from agents.resume_parser_agent import ResumeParserAgent
from agents.roadmap_agent import RoadmapAgent
from agents.skill_gap_agent import SkillGapAgent
from config import ALLOWED_EXTENSIONS, DATABASE_PATH, DEBUG, MAX_CONTENT_LENGTH, REPORT_FOLDER, ROLE_SKILLS_PATH, SECRET_KEY, UPLOAD_FOLDER
from database.database import get_analysis, init_db, save_analysis
from ml.scoring_model import ReadinessScoringModel


app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["REPORT_FOLDER"] = REPORT_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
init_db(DATABASE_PATH)


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


def load_role_skills():
    with open(ROLE_SKILLS_PATH, "r", encoding="utf-8-sig") as file:
        return json.load(file)


ROLE_SKILLS = load_role_skills()
SCORING_MODEL = ReadinessScoringModel()
RESUME_PARSER = ResumeParserAgent(ROLE_SKILLS)
SKILL_GAP_AGENT = SkillGapAgent(ROLE_SKILLS, SCORING_MODEL)
PROJECT_AGENT = ProjectEvaluationAgent(SCORING_MODEL)
RESUME_COACH = ResumeCoachAgent()
INTERVIEW_AGENT = InterviewAgent()
ROADMAP_AGENT = RoadmapAgent()
FINAL_AGENT = FinalPassportAgent(SCORING_MODEL)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_resume(file_storage):
    ext = os.path.splitext(file_storage.filename or "")[1].lower()
    safe_name = secure_filename(file_storage.filename or "") or f"resume{ext}"
    if not safe_name.lower().endswith(ext) and ext:
        safe_name = f"{safe_name}{ext}"
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(file_path)
    return file_path


def write_report(passport):
    report_text = FINAL_AGENT.create_text_report(passport)
    safe_name = secure_filename(passport["student_summary"]["name"] or "student") or "student"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"Career Proof_{safe_name}_{timestamp}.txt"
    report_path = os.path.join(app.config["REPORT_FOLDER"], report_name)
    with open(report_path, "w", encoding="utf-8") as file:
        file.write(report_text)
    return report_path


@app.route("/")
def home():
    return render_template("index.html", roles=ROLE_SKILLS)


@app.route("/analyze", methods=["GET", "POST"])
def analyze():
    if request.method == "GET":
        return render_template("analyze.html", roles=ROLE_SKILLS)

    resume_file = request.files.get("resume")
    target_role = request.form.get("target_role", "").strip()
    student_name = request.form.get("student_name", "").strip()

    if not resume_file or resume_file.filename == "":
        flash("Please upload a resume file.", "error")
        return redirect(url_for("analyze"))
    if not allowed_file(resume_file.filename):
        flash("Only PDF and DOCX resumes are supported.", "error")
        return redirect(url_for("analyze"))
    if target_role not in ROLE_SKILLS:
        flash("Please select a valid target role.", "error")
        return redirect(url_for("analyze"))

    try:
        resume_path = save_uploaded_resume(resume_file)
        parsed_resume = RESUME_PARSER.parse(resume_path)
        if student_name:
            parsed_resume["name"] = student_name

        skill_gap = SKILL_GAP_AGENT.analyze(parsed_resume["skills"], target_role)
        project_result = PROJECT_AGENT.evaluate(parsed_resume["projects"])
        resume_score = SCORING_MODEL.calculate_resume_ats_score(parsed_resume, skill_gap["required_skills"])
        interview_score = SCORING_MODEL.calculate_interview_readiness_score(parsed_resume, skill_gap, project_result)
        resume_coach = RESUME_COACH.generate(parsed_resume, skill_gap, resume_score)
        interview_pack = INTERVIEW_AGENT.generate(parsed_resume, skill_gap, project_result, interview_score)
        roadmap = ROADMAP_AGENT.generate(target_role, skill_gap["missing_skills"], project_result)

        passport = FINAL_AGENT.create(
            parsed_resume=parsed_resume,
            target_role=target_role,
            skill_gap=skill_gap,
            project_result=project_result,
            resume_score=resume_score,
            resume_coach=resume_coach,
            interview_score=interview_score,
            interview_pack=interview_pack,
            roadmap=roadmap,
        )

        report_path = write_report(passport)
        suggestions = {
            "resume": resume_coach["suggestions"],
            "project": project_result["suggestions"],
            "roadmap_focus": roadmap["focus_skills"],
        }
        analysis_id = save_analysis(
            DATABASE_PATH,
            user_name=passport["student_summary"]["name"],
            target_role=target_role,
            extracted_skills=parsed_resume["skills"],
            scores=passport["scores"],
            suggestions=suggestions,
            passport=passport,
            report_path=report_path,
        )
        flash("Skill Passport generated successfully.", "success")
        return redirect(url_for("result", analysis_id=analysis_id))
    except Exception:
        app.logger.exception("Analysis failed")
        flash("Analysis failed. Please check that your file is a valid PDF or DOCX resume and try again.", "error")
        return redirect(url_for("analyze"))


@app.route("/result/<int:analysis_id>")
def result(analysis_id):
    record = get_analysis(DATABASE_PATH, analysis_id)
    if not record:
        abort(404)
    passport = json.loads(record["passport_json"])
    return render_template("result.html", passport=passport, analysis_id=analysis_id)


@app.route("/download/<int:analysis_id>")
def download_report(analysis_id):
    record = get_analysis(DATABASE_PATH, analysis_id)
    if not record:
        abort(404)
    report_dir = os.path.abspath(app.config["REPORT_FOLDER"])
    report_path = os.path.abspath(record["report_path"])
    if os.path.commonpath([report_dir, report_path]) != report_dir or not os.path.exists(report_path):
        passport = json.loads(record["passport_json"])
        report_path = write_report(passport)
    return send_file(report_path, as_attachment=True, download_name=os.path.basename(report_path))


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=DEBUG)
