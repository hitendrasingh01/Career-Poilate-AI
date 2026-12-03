import os
import re


class ResumeParserAgent:
    """Extracts resume text and identifies beginner-friendly resume sections."""

    COMMON_SKILLS = [
        "Python", "Java", "C", "C++", "C#", "JavaScript", "HTML", "CSS", "Bootstrap",
        "React", "Node.js", "Flask", "Django", "SQL", "MySQL", "PostgreSQL", "MongoDB",
        "Git", "GitHub", "APIs", "REST API", "OOP", "Debugging", "Pandas", "NumPy",
        "Excel", "Matplotlib", "Seaborn", "Power BI", "Tableau", "Data Cleaning",
        "Data Visualization", "Scikit-learn", "Machine Learning", "ML Algorithms",
        "Model Evaluation", "Data Preprocessing", "TensorFlow", "PyTorch", "NLP",
        "Computer Vision", "Prompt Engineering", "Generative AI", "LangChain", "LLMs",
        "Deployment", "Streamlit", "Docker", "Responsive Design", "Statistics"
    ]

    SECTION_HEADERS = [
        "summary", "objective", "skills", "technical skills", "education", "projects",
        "project", "experience", "internship", "work experience", "certifications",
        "certification", "courses", "achievements", "activities"
    ]

    def __init__(self, role_skills=None):
        self.known_skills = self._build_skill_library(role_skills or {})

    def parse(self, file_path):
        raw_text = self.extract_text(file_path)
        cleaned_text = self._clean_text(raw_text)
        return {
            "name": self._extract_name(cleaned_text),
            "raw_text": cleaned_text,
            "contact": self._extract_contact_details(cleaned_text),
            "skills": self._extract_skills(cleaned_text),
            "education": self._extract_keyword_lines(cleaned_text, ["b.tech", "btech", "bca", "b.sc", "bsc", "degree", "university", "college", "cgpa", "gpa"]),
            "projects": self._extract_projects(cleaned_text),
            "experience": self._extract_section_items(cleaned_text, ["experience", "internship", "work experience"]),
            "certifications": self._extract_section_items(cleaned_text, ["certifications", "certification", "courses"]),
            "weak_bullets": self._extract_weak_bullets(cleaned_text),
        }

    def extract_text(self, file_path):
        extension = os.path.splitext(file_path)[1].lower()
        if extension == ".pdf":
            return self._extract_pdf_text(file_path)
        if extension == ".docx":
            return self._extract_docx_text(file_path)
        raise ValueError("Unsupported file format. Please upload PDF or DOCX.")

    def _extract_pdf_text(self, file_path):
        try:
            from PyPDF2 import PdfReader
        except ImportError as exc:
            raise ImportError("PyPDF2 is required for PDF parsing. Run pip install -r requirements.txt") from exc
        reader = PdfReader(file_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    def _extract_docx_text(self, file_path):
        try:
            from docx import Document
        except ImportError as exc:
            raise ImportError("python-docx is required for DOCX parsing. Run pip install -r requirements.txt") from exc
        document = Document(file_path)
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        table_text = []
        for table in document.tables:
            for row in table.rows:
                table_text.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs + table_text)

    def _build_skill_library(self, role_skills):
        skills = set(self.COMMON_SKILLS)
        for profile in role_skills.values():
            skills.update(profile.get("required_skills", []))
            skills.update(profile.get("nice_to_have", []))
        return sorted(skills, key=len, reverse=True)

    def _clean_text(self, text):
        text = text.replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _extract_name(self, text):
        for line in text.splitlines()[:8]:
            candidate = line.strip(" -|")
            lower = candidate.lower()
            if not candidate or len(candidate) > 60:
                continue
            if any(word in lower for word in ["resume", "curriculum", "email", "phone", "linkedin", "github"]):
                continue
            if re.search(r"[A-Za-z]{2,}", candidate):
                return candidate
        return "Student"

    def _extract_contact_details(self, text):
        email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        phone_match = re.search(r"(\+?\d[\d\s-]{8,}\d)", text)
        linkedin_match = re.search(r"(https?://)?(www\.)?linkedin\.com/[^\s]+", text, re.IGNORECASE)
        github_match = re.search(r"(https?://)?(www\.)?github\.com/[^\s]+", text, re.IGNORECASE)
        return {
            "email": email_match.group(0) if email_match else "",
            "phone": phone_match.group(0).strip() if phone_match else "",
            "linkedin": linkedin_match.group(0) if linkedin_match else "",
            "github": github_match.group(0) if github_match else "",
        }

    def _extract_skills(self, text):
        lower_text = text.lower()
        found = []
        for skill in self.known_skills:
            pattern = re.escape(skill.lower()).replace(r"\ ", r"[\s-]+")
            if re.search(rf"(?<![a-z0-9+#.]){pattern}(?![a-z0-9+#.])", lower_text):
                found.append(skill)
        return sorted(set(found), key=str.lower)

    def _extract_keyword_lines(self, text, keywords, limit=8):
        lines = []
        for line in text.splitlines():
            lower = line.lower()
            if any(keyword in lower for keyword in keywords):
                cleaned = line.strip(" -")
                if cleaned and cleaned not in lines:
                    lines.append(cleaned)
            if len(lines) >= limit:
                break
        return lines

    def _extract_section_items(self, text, target_headers):
        section_lines = self._collect_section_lines(text, target_headers)
        return self._chunk_lines(section_lines) if section_lines else []

    def _extract_projects(self, text):
        project_lines = self._collect_section_lines(text, ["projects", "project"])
        if not project_lines:
            project_lines = self._extract_keyword_lines(text, ["project", "built", "developed", "created", "designed"], limit=8)
        return self._chunk_lines(project_lines)

    def _collect_section_lines(self, text, target_headers):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        collecting = False
        collected = []
        for line in lines:
            normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()
            looks_like_header = len(line) <= 45 and any(header == normalized for header in self.SECTION_HEADERS)
            if any(header == normalized for header in target_headers):
                collecting = True
                continue
            if collecting and looks_like_header:
                break
            if collecting:
                collected.append(line)
        return collected[:18]

    def _chunk_lines(self, lines):
        chunks = []
        current = []
        for line in lines:
            starts_new = bool(re.match(r"^[-*]?\s*(project\s*\d*|[A-Z][A-Za-z0-9 ]{3,35}:)", line))
            if starts_new and current:
                chunks.append(" ".join(current).strip())
                current = []
            current.append(line.strip(" -*"))
        if current:
            chunks.append(" ".join(current).strip())
        return [chunk for chunk in chunks if len(chunk.split()) >= 4][:6]

    def _extract_weak_bullets(self, text):
        weak_bullets = []
        weak_starters = ("worked on", "responsible for", "helped", "made", "did", "created a")
        for line in text.splitlines():
            cleaned = line.strip(" -*")
            if cleaned.lower().startswith(weak_starters) and len(cleaned.split()) >= 4:
                weak_bullets.append(cleaned)
        return weak_bullets[:5]
