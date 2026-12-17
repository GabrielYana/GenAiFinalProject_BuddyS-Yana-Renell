"""Simple offline tools for WorkWise PH."""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from tools.retrieval import search


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class KnowledgeInput(StrictInput):
    query: str = Field(min_length=3, max_length=300)


def search_knowledge(query: str):
    matches = search(query)
    if not matches:
        return {"status": "no_match", "message": "The local knowledge base did not contain a useful match."}
    return {"status": "ok", "matches": matches}


class PayEstimateInput(StrictInput):
    hourly_rate_php: float = Field(gt=0, le=100000, description="User-provided hourly rate in Philippine pesos.")
    hours_per_week: float = Field(gt=0, le=168, description="Paid work hours per week.")
    weeks: int = Field(ge=1, le=52, description="Number of weeks to estimate.")


def estimate_gross_pay(hourly_rate_php: float, hours_per_week: float, weeks: int):
    weekly = hourly_rate_php * hours_per_week
    total = weekly * weeks
    return {
        "status": "ok",
        "currency": "PHP",
        "hourly_rate_php": round(hourly_rate_php, 2),
        "hours_per_week": hours_per_week,
        "weeks": weeks,
        "estimated_weekly_gross_php": round(weekly, 2),
        "estimated_total_gross_php": round(total, 2),
        "note": "Arithmetic estimate only. Excludes taxes, statutory deductions, overtime premiums, holiday pay, night differential, allowances, and other adjustments.",
    }


class ChecklistInput(StrictInput):
    role: str = Field(min_length=2, max_length=100)
    experience_level: Literal["student", "entry_level", "experienced", "career_shifter"]
    application_stage: Literal["before_applying", "interview", "onboarding"]


def create_job_checklist(role: str, experience_level: str, application_stage: str):
    common = [
        "Read the job description and list the required responsibilities and skills.",
        "Prepare a truthful, updated resume with clear contact information.",
        "Check the employer and vacancy details through reliable channels.",
    ]
    level_items = {
        "student": ["Include relevant coursework, school projects, OJT, volunteering, and transferable skills."],
        "entry_level": ["Highlight relevant projects, internships, certificates, and examples of learning quickly."],
        "experienced": ["Add measurable achievements and responsibilities from relevant previous roles."],
        "career_shifter": ["Explain transferable skills and connect prior experience to the new role."],
    }
    stage_items = {
        "before_applying": [
            "Tailor your resume to the role without adding skills or experience you do not have.",
            "Prepare the requested documents and submit them through the stated official channel.",
        ],
        "interview": [
            "Practise a short introduction and examples that show your skills and problem-solving.",
            "Prepare questions about duties, schedule, training, supervision, and next steps.",
            "Confirm the interview date, time, location or online meeting link, and contact person.",
        ],
        "onboarding": [
            "Read the written offer and ask about duties, pay basis, schedule, workplace, and policies.",
            "Confirm which documents are required and submit personal information only through verified channels.",
            "Keep copies of your signed employment documents and onboarding instructions.",
        ],
    }
    return {
        "status": "ok",
        "role": role,
        "experience_level": experience_level,
        "application_stage": application_stage,
        "checklist": common + level_items[experience_level] + stage_items[application_stage],
        "note": "General preparation guidance. Follow the employer's verified instructions and do not submit false information.",
    }


class ResourceInput(StrictInput):
    topic: Literal["job_search", "career_support", "skills_training", "worker_information", "youth_employment"]

RESOURCE_DIRECTORY = {
    "job_search": [
        {"name": "PhilJobNet", "description": "DOLE's online job and applicant matching system; check current listings and employer details on the official portal.", "url": "https://philjobnet.gov.ph/"},
        {"name": "Public Employment Service Office (PESO)", "description": "Local employment facilitation, job referrals, labour market information, and career coaching. Contact your city or municipal PESO for local details.", "url": "https://dole.gov.ph/public-employment-services-pes-contents/"},
    ],
    "career_support": [
        {"name": "Public Employment Service Office (PESO)", "description": "Employment coaching, career counselling, referrals, and labour market information through local government units.", "url": "https://dole.gov.ph/public-employment-services-pes-contents/"},
        {"name": "PhilJobNet", "description": "Official DOLE job and applicant matching information for jobseekers.", "url": "https://ble.dole.gov.ph/about-philjobnet/"},
    ],
    "skills_training": [
        {"name": "TESDA", "description": "Official information about technical-vocational education, skills development, training programs, and services.", "url": "https://www.tesda.gov.ph/"},
        {"name": "TESDA Online Program information", "description": "TESDA information about flexible online technical education and skills development.", "url": "https://www.tesda.gov.ph/Media/NewsDetail/20298"},
    ],
    "worker_information": [
        {"name": "DOLE Labor Code reference", "description": "Official DOLE access point for the Labor Code of the Philippines; consult the full and current text for specific situations.", "url": "https://dole.gov.ph/labor-code-of-the-philippines-2/"},
        {"name": "DOLE Book 3 - Conditions of Employment", "description": "Official reference covering conditions of employment, including wages, working conditions, and rest periods.", "url": "https://dole.gov.ph/book-3-conditions-of-employment/"},
    ],
    "youth_employment": [
        {"name": "Public Employment Service Office (PESO)", "description": "PESO serves jobseekers and students and provides information about employment facilitation and DOLE programs.", "url": "https://dole.gov.ph/public-employment-services-pes-contents/"},
        {"name": "PhilJobNet", "description": "DOLE job and applicant matching information for eligible jobseekers; check current account and eligibility requirements on the official site.", "url": "https://ble.dole.gov.ph/about-philjobnet/"},
    ],
}


def find_employment_resources(topic: str):
    resources = RESOURCE_DIRECTORY.get(topic, [])
    if not resources:
        return {"status": "not_found", "topic": topic, "resources": []}
    return {"status": "found", "topic": topic, "resources": resources,
            "note": "Curated official/public links, not live job results. Verify current details, eligibility, and availability on the linked websites."}
