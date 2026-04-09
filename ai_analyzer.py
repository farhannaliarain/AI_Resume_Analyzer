"""
ai_analyzer.py - Handles all AI interactions using LangChain + Mistral AI
"""

import os
import json

from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ─────────────────────────────────────────────
# Model Factory
# ─────────────────────────────────────────────

def get_llm(temperature: float = 0.3) -> ChatMistralAI:
    """
    Initialize and return a LangChain ChatMistralAI model.
    Reads MISTRAL_API_KEY from the environment.
    """
    api_key = os.environ.get("MISTRAL_API_KEY")
    if not api_key:
        raise ValueError(
            "MISTRAL_API_KEY not found. "
            "Please set it in your .env file or environment variables.\n"
            "Get your key at: https://console.mistral.ai"
        )
    return ChatMistralAI(
        model="mistral-large-latest",
        api_key=api_key,
        temperature=temperature,
    )


# ─────────────────────────────────────────────
# 1. Structure Resume  (JSON output)
# ─────────────────────────────────────────────

def structure_resume(llm: ChatMistralAI, raw_text: str) -> dict:
    """
    Use LangChain + Mistral to parse raw resume text into structured JSON.
    """
    system_template = (
        "You are an expert resume parser. "
        "Extract the resume into structured JSON. "
        "Return ONLY valid JSON — no markdown fences, no explanation."
    )

    human_template = """Extract and structure the following resume into this exact JSON schema
(use empty string or empty list when a field is not present):

{{
  "contact_info": {{
    "name": "", "email": "", "phone": "",
    "location": "", "linkedin": "", "github": "", "website": ""
  }},
  "summary": "",
  "experience": [
    {{"title": "", "company": "", "duration": "", "responsibilities": []}}
  ],
  "education": [
    {{"degree": "", "institution": "", "year": "", "gpa": ""}}
  ],
  "skills": {{
    "technical": [], "soft": [], "languages": [], "tools": []
  }},
  "certifications": [],
  "projects": [
    {{"name": "", "description": "", "technologies": []}}
  ],
  "achievements": [],
  "languages_spoken": []
}}

Resume text:
{raw_text}"""

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template(human_template),
    ])

    # LangChain LCEL chain: prompt | llm | str output parser
    chain = prompt | llm | StrOutputParser()
    content = chain.invoke({"raw_text": raw_text}).strip()

    # Strip markdown fences if model includes them
    if content.startswith("```"):
        parts = content.split("```")
        content = parts[1] if len(parts) > 1 else content
        if content.startswith("json"):
            content = content[4:]
    content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"raw_structured": content}


# ─────────────────────────────────────────────
# 2. Analyze Resume
# ─────────────────────────────────────────────

def analyze_resume(llm: ChatMistralAI, structured_resume: dict, raw_text: str) -> str:
    """
    Provide deep feedback on the resume using a LangChain prompt chain.
    """
    system_template = (
        "You are a senior career coach and hiring manager with 15+ years of experience "
        "reviewing thousands of resumes. Give honest, specific, and actionable feedback."
    )

    human_template = """Analyze the resume below and provide detailed feedback.

STRUCTURED RESUME (JSON):
{resume_json}

RAW TEXT (first 3000 chars for context):
{raw_text_snippet}

Respond in this exact structure:

## 📊 OVERALL SCORE
Score out of 100 with brief justification.

## ✅ STRENGTHS
4-6 specific strengths with explanations.

## ⚠️ WEAKNESSES
4-6 specific weaknesses or gaps with explanations.

## 🔧 RECOMMENDED IMPROVEMENTS
6-10 concrete, actionable improvements. Be specific — not generic.

## 📝 CONTENT QUALITY
- Summary/Objective assessment
- Experience descriptions (achievement-focused? metrics used?)
- Skills section assessment
- Education section assessment

## 🎨 FORMAT & PRESENTATION TIPS
Structure, readability, length, and formatting best practices.

## 💡 MISSING ELEMENTS
Important sections or information absent from the resume."""

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template(human_template),
    ])

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "resume_json": json.dumps(structured_resume, indent=2),
        "raw_text_snippet": raw_text[:3000],
    }).strip()


# ─────────────────────────────────────────────
# 3. Compare Resume with Job Description
# ─────────────────────────────────────────────

def compare_with_job_description(
    llm: ChatMistralAI,
    structured_resume: dict,
    raw_text: str,
    job_description: str,
) -> str:
    """
    Compare resume against a job description using a LangChain chain.
    """
    system_template = (
        "You are an expert ATS specialist and career coach. "
        "Give a thorough, honest comparison between a resume and a job description."
    )

    human_template = """Compare this resume against the job description below.

RESUME (JSON):
{resume_json}

JOB DESCRIPTION:
{job_description}

Respond in this exact structure:

## 🎯 MATCH SCORE
Compatibility score out of 100 with explanation.

## ✅ MATCHING QUALIFICATIONS
Skills, experience, and qualifications that MATCH.

## ❌ MISSING REQUIREMENTS
Required skills or experience MISSING from the resume.

## 🔑 KEY KEYWORDS ANALYSIS
- Keywords from job description FOUND in resume: (list)
- Important keywords MISSING from resume: (list)
- ATS optimization score and tips

## 📈 GAP ANALYSIS
Detailed gap analysis between resume and job requirements.

## 🚀 HOW TO TAILOR THIS RESUME
Specific changes to better match this job:
1. What to add
2. What to emphasize
3. What to reword
4. Skills to highlight or acquire

## 💼 INTERVIEW PREPARATION TIPS
Key areas the candidate should prepare to address in interviews.

## 🏆 VERDICT
Should they apply? Realistic chance of getting an interview?"""

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template(human_template),
    ])

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "resume_json": json.dumps(structured_resume, indent=2),
        "job_description": job_description,
    }).strip()


# ─────────────────────────────────────────────
# 4. Suggest Matching Jobs
# ─────────────────────────────────────────────

def suggest_matching_jobs(llm: ChatMistralAI, structured_resume: dict) -> str:
    """
    Suggest matching job titles, industries, and career paths using LangChain.
    """
    system_template = (
        "You are a career counselor and job market expert. "
        "Provide realistic, encouraging, and specific career guidance."
    )

    human_template = """Based on this resume, suggest the best matching job opportunities.

RESUME (JSON):
{resume_json}

Respond in this exact structure:

## 🎯 TOP JOB TITLE MATCHES
8-10 specific job titles ranked by fit.

## 🏢 BEST INDUSTRIES
5-6 industries where this candidate would excel and why.

## 📍 CAREER LEVEL ASSESSMENT
Current level (Entry/Mid/Senior/Executive) and what roles are realistic.

## 🔮 CAREER PATH SUGGESTIONS
- Short-term (1-2 years): Suggested next roles
- Mid-term (3-5 years): Where they could be
- Long-term (5+ years): Career ceiling based on current trajectory

## 💰 SALARY RANGE ESTIMATE
Estimated ranges for their experience level (note: varies by location).

## 🌟 COMPETITIVE ADVANTAGES
What makes this candidate stand out in the market?

## 📚 SKILLS TO DEVELOP
Skills that would significantly boost their market value."""

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template(human_template),
    ])

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "resume_json": json.dumps(structured_resume, indent=2),
    }).strip()
