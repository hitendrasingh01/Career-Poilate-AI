from config import GEMINI_API_KEY, GEMINI_MODEL


class GenerativeAIHelper:
    """Optional Gemini wrapper with safe template-based fallback output."""

    def __init__(self):
        self.model = None
        if not GEMINI_API_KEY:
            return
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel(GEMINI_MODEL)
        except Exception:
            self.model = None

    def generate(self, prompt, fallback_text):
        if not self.model:
            return fallback_text
        try:
            response = self.model.generate_content(prompt)
            text = getattr(response, "text", "").strip()
            return text or fallback_text
        except Exception:
            return fallback_text
