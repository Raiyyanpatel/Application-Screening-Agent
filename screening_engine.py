from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple, Optional
import csv
import json
import re
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()


@dataclass
class Application:
    name: str
    email: str
    role_applied: str
    skills: str
    experience: str
    motivation: str
    availability: str


@dataclass
class ScreeningResult:
    final_score: float
    priority: str
    strengths_summary: str
    risk_flags: List[str]
    recommended_action: str


ROLE_KEYWORDS: Dict[str, List[str]] = {
    "program management intern": [
        "project",
        "coordination",
        "stakeholder",
        "planning",
        "execution",
        "event",
    ],
    "research intern": [
        "research",
        "analysis",
        "literature",
        "data",
        "report",
        "survey",
    ],
    "operations intern": [
        "operations",
        "process",
        "documentation",
        "excel",
        "workflow",
        "tracking",
    ],
    "communications intern": [
        "writing",
        "communication",
        "content",
        "copy",
        "social media",
        "storytelling",
    ],
}

MISSION_KEYWORDS = [
    "education",
    "impact",
    "underserved",
    "community",
    "social",
    "non-profit",
    "ngo",
    "learners",
]


# Initialize OpenAI client
API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please set it in .env file.")

client = OpenAI(api_key=API_KEY)


def evaluate_application_with_ai(app: Application) -> ScreeningResult:
    """
    Use OpenAI API to evaluate an application using Claude-like prompt.
    """
    prompt = f"""You are an expert recruiter for Vriddhikar, an education-focused non-profit organization.

Evaluate the following candidate application and provide a structured assessment.

Candidate Information:
- Name: {app.name}
- Email: {app.email}
- Role Applied: {app.role_applied}
- Skills: {app.skills}
- Experience: {app.experience}
- Motivation: {app.motivation}
- Availability: {app.availability}

Provide your assessment in the following JSON format ONLY (no additional text):
{{
  "final_score": <float between 1.0 and 10.0>,
  "priority": "<High|Medium|Low>",
  "strengths_summary": "<2-3 sentence summary of key strengths>",
  "risk_flags": ["<risk 1>", "<risk 2>", "<risk 3 if applicable>"],
  "recommended_action": "<Interview|Keep in waitlist|Reject>"
}}

Scoring criteria:
- Role-relevant skills match (0-10)
- Mission alignment with education/social impact (0-10)
- Communication clarity and professionalism (0-10)
- Availability and commitment level (0-10)

Final score should be the average of these 4 dimensions, rounded to 1 decimal place."""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a recruiter. Respond only with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        response_text = response.choices[0].message.content.strip()
        
        # Try to extract JSON from response
        try:
            result_dict = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to find JSON in the response if it has extra text
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result_dict = json.loads(json_match.group())
            else:
                raise ValueError("Could not parse AI response as JSON")
        
        return ScreeningResult(
            final_score=float(result_dict.get("final_score", 5.0)),
            priority=result_dict.get("priority", "Medium"),
            strengths_summary=result_dict.get("strengths_summary", "Candidate shows potential."),
            risk_flags=result_dict.get("risk_flags", ["No major risks identified"]),
            recommended_action=result_dict.get("recommended_action", "Keep in waitlist")
        )
    except Exception as e:
        print(f"Warning: AI evaluation failed ({str(e)}). Falling back to local scoring.")
        return evaluate_application(app)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _extract_hours_per_week(availability: str) -> float:
    match = re.search(r"(\d+(?:\.\d+)?)\s*hours?\s*/?\s*week", _normalize(availability))
    if match:
        return float(match.group(1))
    return 0.0


def _extract_months(availability: str) -> float:
    match = re.search(r"(\d+(?:\.\d+)?)\s*months?", _normalize(availability))
    if match:
        return float(match.group(1))
    return 0.0


def _score_role_relevant_skills(app: Application) -> Tuple[float, List[str], List[str]]:
    role = _normalize(app.role_applied)
    keywords = ROLE_KEYWORDS.get(role, [])
    content = _normalize(f"{app.skills} {app.experience}")

    if not keywords:
        matched = sum(1 for token in ["project", "research", "communication", "excel", "analysis"] if token in content)
        ratio = min(1.0, matched / 3)
    else:
        matched = sum(1 for keyword in keywords if keyword in content)
        ratio = matched / len(keywords)

    score = round(min(10.0, max(1.0, 2.0 + ratio * 8.0)), 1)

    strengths: List[str] = []
    risks: List[str] = []
    if ratio >= 0.65:
        strengths.append("Strong role-relevant skill alignment")
    elif ratio >= 0.4:
        strengths.append("Moderate role-relevant skill alignment")
    else:
        risks.append("Limited role-specific evidence")

    return score, strengths, risks


def _score_motivation_alignment(app: Application) -> Tuple[float, List[str], List[str]]:
    motivation = _normalize(app.motivation)
    keyword_hits = sum(1 for keyword in MISSION_KEYWORDS if keyword in motivation)
    length_bonus = 1 if len(motivation.split()) >= 20 else 0

    raw = min(10.0, 3.0 + keyword_hits * 1.2 + length_bonus * 1.2)
    score = round(max(1.0, raw), 1)

    strengths: List[str] = []
    risks: List[str] = []

    if keyword_hits >= 2:
        strengths.append("Good mission and impact alignment")
    else:
        risks.append("Mission alignment is not clearly articulated")

    if len(motivation.split()) < 10:
        risks.append("Motivation statement is too brief")

    return score, strengths, risks


def _score_communication_clarity(app: Application) -> Tuple[float, List[str], List[str]]:
    text = _normalize(f"{app.experience}. {app.motivation}")
    words = text.split()
    wc = len(words)

    sentence_count = max(1, len(re.findall(r"[.!?]", f"{app.experience} {app.motivation}")))
    avg_sentence_len = wc / sentence_count

    # Balance between too short and too long
    if wc < 15:
        score = 4.5
    elif wc <= 90:
        score = 8.2
    else:
        score = 7.2

    if avg_sentence_len > 35:
        score -= 1.0

    score = round(max(1.0, min(10.0, score)), 1)

    strengths: List[str] = []
    risks: List[str] = []
    if score >= 8:
        strengths.append("Clear and structured communication")
    elif score <= 5:
        risks.append("Communication lacks detail and clarity")

    return score, strengths, risks


def _score_availability(app: Application) -> Tuple[float, List[str], List[str]]:
    hours = _extract_hours_per_week(app.availability)
    months = _extract_months(app.availability)

    # Availability weighting: hours are slightly more important than duration
    hours_score = min(10.0, (hours / 20.0) * 10.0) if hours > 0 else 2.0
    months_score = min(10.0, (months / 6.0) * 10.0) if months > 0 else 2.0
    score = round(max(1.0, min(10.0, (hours_score * 0.6 + months_score * 0.4))), 1)

    strengths: List[str] = []
    risks: List[str] = []

    if hours >= 15 and months >= 4:
        strengths.append("Strong availability and commitment")
    if hours and hours < 8:
        risks.append("Very limited weekly availability")
    if months and months < 3:
        risks.append("Short commitment duration")
    if not hours and not months:
        risks.append("Availability details are unclear")

    return score, strengths, risks


def _priority_from_score(final_score: float) -> str:
    if final_score >= 8.0:
        return "High"
    if final_score >= 6.0:
        return "Medium"
    return "Low"


def _action_from_priority(priority: str) -> str:
    if priority == "High":
        return "Interview"
    if priority == "Medium":
        return "Keep in waitlist"
    return "Reject"


def evaluate_application(app: Application) -> ScreeningResult:
    s1, strengths1, risks1 = _score_role_relevant_skills(app)
    s2, strengths2, risks2 = _score_motivation_alignment(app)
    s3, strengths3, risks3 = _score_communication_clarity(app)
    s4, strengths4, risks4 = _score_availability(app)

    final_score = round((s1 + s2 + s3 + s4) / 4.0, 1)
    priority = _priority_from_score(final_score)
    action = _action_from_priority(priority)

    strengths = strengths1 + strengths2 + strengths3 + strengths4
    risks = (risks1 + risks2 + risks3 + risks4)[:3]

    if not strengths:
        strengths_summary = "Candidate shows basic potential with limited role-aligned details."
    else:
        strengths_summary = "; ".join(strengths[:3]) + "."

    if not risks:
        risks = ["No major risk flag identified"]

    return ScreeningResult(
        final_score=final_score,
        priority=priority,
        strengths_summary=strengths_summary,
        risk_flags=risks,
        recommended_action=action,
    )


def generate_followup_email(name: str, role: str, result: ScreeningResult) -> str:
    if result.recommended_action == "Interview":
        return (
            f"Hi {name},\n\n"
            f"Thank you for applying for the {role} role. "
            "We are happy to move forward with an interview round based on your profile. "
            "Please share 2-3 suitable time slots this week for a short discussion.\n\n"
            "Best regards,\nVriddhikar Team"
        )

    if result.recommended_action == "Keep in waitlist":
        return (
            f"Hi {name},\n\n"
            f"Thank you for applying for the {role} role. "
            "Your application is currently on our waitlist, and we will reconnect if a suitable opening is available. "
            "We appreciate your interest in our mission.\n\n"
            "Best regards,\nVriddhikar Team"
        )

    return (
        f"Hi {name},\n\n"
        f"Thank you for applying for the {role} role. "
        "After reviewing current requirements, we are unable to proceed at this stage. "
        "We appreciate your time and encourage you to apply again in the future.\n\n"
        "Best regards,\nVriddhikar Team"
    )


def result_to_json(result: ScreeningResult) -> str:
    return json.dumps(asdict(result), indent=2)


def process_applications_csv(input_csv_path: str, output_csv_path: str, use_ai: bool = True) -> int:
    """Process incoming applications and write scored output to a new CSV."""
    with open(input_csv_path, "r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)

    output_rows = []
    for row in rows:
        app = Application(
            name=row.get("name", "").strip(),
            email=row.get("email", "").strip(),
            role_applied=row.get("role_applied", "").strip(),
            skills=row.get("skills", "").strip(),
            experience=row.get("experience", "").strip(),
            motivation=row.get("motivation", "").strip(),
            availability=row.get("availability", "").strip(),
        )
        
        # Use AI evaluation if enabled, otherwise fall back to local scoring
        if use_ai:
            result = evaluate_application_with_ai(app)
        else:
            result = evaluate_application(app)
            
        email_draft = generate_followup_email(app.name or "Candidate", app.role_applied or "the role", result)

        output_rows.append(
            {
                "name": app.name,
                "email": app.email,
                "role_applied": app.role_applied,
                "final_score": result.final_score,
                "priority": result.priority,
                "strengths_summary": result.strengths_summary,
                "risk_flags": " | ".join(result.risk_flags),
                "recommended_action": result.recommended_action,
                "status": "Interview Scheduled" if result.priority == "High" else "Pending Review",
                "email_draft": email_draft.replace("\n", " "),
            }
        )

    fieldnames = [
        "name",
        "email",
        "role_applied",
        "final_score",
        "priority",
        "strengths_summary",
        "risk_flags",
        "recommended_action",
        "status",
        "email_draft",
    ]

    with open(output_csv_path, "w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    return len(output_rows)
