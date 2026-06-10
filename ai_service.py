import google.generativeai as genai

genai.configure(api_key="YOUR_GEMINI_API_KEY")

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_health_remark(glucose, haemoglobin, cholesterol):

    prompt = f"""
    You are a healthcare assistant.

    Analyze the patient values below:

    Glucose: {glucose}
    Haemoglobin: {haemoglobin}
    Cholesterol: {cholesterol}

    Return exactly in this format:

    Assessment: <short assessment>

    Risk Level: <Low/Moderate/High>

    Recommendation: <one short recommendation>

    Rules:
    - Plain text only
    - No markdown
    - No bullet points
    - Maximum 30 words
    """

    response = model.generate_content(prompt)

    return response.text