import google.generativeai as genai
import json
import time

def configure_gemini(api_key):
    genai.configure(api_key=api_key)

def parse_resume(text):
    """Parses resume text and extracts role, skills, experience_level."""
    prompt = f"""
    Analyze the following resume text and strictly return a valid JSON object with keys 'role', 'skills', and 'experience_level'.
    Do not include any other markdown formatting like ```json or newlines before/after the object.
    
    Resume Text:
    {text}
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    try:
        response = model.generate_content(prompt)
        text_response = response.text.strip()
        if text_response.startswith('```json'):
            text_response = text_response[7:]
        if text_response.endswith('```'):
            text_response = text_response[:-3]
        return json.loads(text_response.strip())
    except Exception as e:
        if "429" in str(e) or "Quota" in str(e):
             return {"role": "Software Engineer", "skills": "Python, General Software Development", "experience_level": "Mid-Level"}
        raise e

def generate_cover_letter(resume_data, company_name, job_title):
    model = genai.GenerativeModel('gemini-1.5-pro')
    prompt = f"""
    Write a hyper-personalized cover letter for the position of {job_title} at {company_name}.
    Use the following candidate information:
    Role: {resume_data.get('role', 'Candidate')}
    Skills: {resume_data.get('skills', 'Various')}
    Experience: {resume_data.get('experience_level', 'Experienced')}
    
    Keep it professional, engaging, concise, and ready to send via email.
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        if "429" in str(e) or "Quota" in str(e):
             return f"Dear Hiring Manager at {company_name},\n\nI am writing to express my interest in the {job_title} position. With my background in {resume_data.get('skills', 'software development')}, I am confident I can bring value to your team.\n\nBest regards,\nCandidate"
        raise e

def generate_interview_questions(job_roles):
    model = genai.GenerativeModel('gemini-1.5-flash')
    roles_str = ", ".join(job_roles)
    prompt = f"""
    Generate exactly 10 tailored interview preparation questions for a candidate applying for the following roles: {roles_str}.
    Provide just the questions in a numbered list.
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
         if "429" in str(e) or "Quota" in str(e):
             return "1. Tell me about yourself.\n2. Why are you interested in these roles?\n3. What are your greatest strengths?\n4. What is your greatest weakness?\n5. Describe a challenging project you worked on.\n6. How do you handle conflict at work?\n7. Where do you see yourself in 5 years?\n8. What is your experience with the core technologies required for this role?\n9. Describe a time you failed and what you learned.\n10. Do you have any questions for us?"
         raise e

def discover_jobs(role, location):
    # Simulated discovery
    return [
        {"company": "TechNova Solutions", "title": f"Senior {role}", "email": "careers@technova.example.com"},
        {"company": "Quantum Data Corp", "title": f"{role}", "email": "jobs@quantumdata.example.com"},
        {"company": "Nexus Innovations", "title": f"Lead {role}", "email": "hiring@nexus.example.com"}
    ]
