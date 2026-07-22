from google import genai

class LLMAnalyzer:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = genai.Client(api_key=self.api_key)

    def _generate_content(self, prompt: str) -> str:
        """Internal method to call Gemini API, useful for mocking."""
        response = self.client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt
        )
        return response.text

    def analyze_notes(self, text: str) -> str:
        prompt = f"""
다음은 엔터테인먼트 기업의 재무제표 주석 텍스트입니다.
이 텍스트에서 '무형자산(전속계약권)'의 금액, 상각 정책, 손상차손 인식 여부를 추출하여 요약해주세요.

[주석 텍스트]
{text}
"""
        return self._generate_content(prompt)
