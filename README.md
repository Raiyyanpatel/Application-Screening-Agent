# Application Screening Software

This repository contains a working software implementation of the AI workflow from the assignment. The system now leverages **OpenAI's GPT-3.5-turbo API** for intelligent candidate evaluation, combining automated screening with explainable AI decision-making.

## 1. What We Built

The software solves a real internal operations problem with AI-powered automation:
- Incoming internship and volunteer applications are screened automatically using OpenAI.
- Each candidate receives a score, priority label, strengths summary, and risk flags.
- Recommended next action is generated: Interview, Keep in waitlist, or Reject.
- A follow-up email draft is auto-created for operational speed.

The system supports 2 operating modes:
1. **AI-Powered Mode** (Default): Uses OpenAI API for intelligent evaluation.
2. **Local Mode**: Falls back to rule-based heuristics if API is unavailable.

The system supports 2 usage interfaces:
1. Interactive web app for one-by-one screening.
2. Batch mode through CSV for processing many applications at once.

## 2. Why This Matters

Manual application review is repetitive and inconsistent during high-volume periods. This software provides:
- Faster first-level screening with AI analysis.
- Consistent evaluation criteria powered by a language model.
- Explainable outputs with strengths and risk flags.
- Better triage so humans focus on high-value decisions.

By integrating **OpenAI's GPT-3.5-turbo**, the system now provides:
- Nuanced understanding of candidate profiles beyond keyword matching.
- Natural language analysis of motivation and fit.
- Contextual risk assessment.
- More human-like decision reasoning.

This directly aligns with the assignment requirement: practical **AI-powered workflow automation** with minimal human intervention.

## 3. Project Structure

- `screening_engine.py`
	- Core data models and scoring logic.
	- Priority and action mapping.
	- Follow-up email generation.
	- CSV processing utility.

- `automation.py`
	- Command-line runner for batch processing.
	- Input validation and output generation.

- `app.py`
	- Streamlit UI with 2 tabs:
	- Single Application evaluation.
	- Batch CSV upload and output download.

- `sample_applications.csv`
	- Sample dataset for demo and testing.

- `screening_output.csv`
	- Generated sample output after batch run.

- `requirements.txt`
	- Python dependency list.

## 4. End-to-End Workflow

1. Input arrives as form-like fields (name, role, skills, motivation, availability).
2. Application object is created.
3. **API Call**: Candidate profile is sent to OpenAI's GPT-3.5-turbo.
4. **AI Analysis**: OpenAI evaluates on 4 dimensions and returns structured JSON.
5. **Parsing**: System extracts score, priority, strengths, risks, and action.
6. **Fallback**: If API fails, local rule-based scoring is used automatically.
7. Follow-up email draft is generated automatically.
8. Output is shown in UI or written to output CSV.

## 5. Scoring Logic (AI-Powered & Intelligent)

The screening strategy now uses **OpenAI's GPT-3.5-turbo** for intelligent evaluation with fallback to local heuristics.

### 5.1 AI Evaluation Method
- Candidate profiles are structured with clear evaluation criteria.
- OpenAI scores across: skills, mission alignment, communication, availability.
- System enforces JSON output format for consistent parsing.
- Temperature set to 0.7 for balanced determinism and creativity.

### 5.2 Evaluation Dimensions (AI-Assessed)
- **Role Relevance (0-10)**: How well candidate's skills align with role requirements.
- **Mission Alignment (0-10)**: Candidate's commitment to education and social impact.
- **Communication (0-10)**: Clarity, professionalism, and depth in communication.
- **Availability (0-10)**: Weekly hours and commitment duration adequacy.

### 5.3 Priority and Action Mapping

Priority based on final score:
- **High** (score ≥ 8.0): Strong evaluation across all dimensions
- **Medium** (6.0 ≤ score < 8.0): Moderate fit with development potential
- **Low** (score < 6.0): Significant gaps or misalignment

Recommended action:
- High → **Interview** (move to next round)
- Medium → **Keep in waitlist** (backup candidate pool)
- Low → **Reject** (not suitable at this time)

## 6. Input and Output Contract

### Input CSV Columns
- name
- email
- role_applied
- skills
- experience
- motivation
- availability

### Output CSV Columns
- name
- email
- role_applied
- final_score
- priority
- strengths_summary
- risk_flags
- recommended_action
- status
- email_draft

## 7. How to Run

### 7.1 Prerequisites
- Python 3.11 or newer recommended.
- OpenAI API key (set in `.env` file).

### 7.2 Setup: Create `.env` File

Create a `.env` file in the project directory:

```
OPENAI_API_KEY=your-openai-api-key-here
```

### 7.3 Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 7.4 Run Batch Processing (AI-Powered)

```bash
python automation.py --input sample_applications.csv --output screening_output_ai.csv
```

Expected output:
- `screening_output_ai.csv` with AI-evaluated results
- Terminal message confirming number of processed applications

### 7.5 Run Web Application

Preferred command:

```bash
python -m streamlit run app.py --server.port 8501
```

Open in browser:
- http://localhost:8501

Web app features 3 tabs:
1. **Single Application (AI)**: Evaluate one candidate with AI
2. **Batch CSV Processing (AI)**: Upload and process multiple candidates
3. **Local Scoring (No AI)**: Test heuristic-based fallback mode

## 8. What Has Already Been Executed

The project has been validated with **live OpenAI API**:
1. Dependencies installed successfully.
2. OpenAI client initialized with API key from `.env`.
3. **Batch processing executed with AI evaluation** on sample data.
4. `screening_output_ai.csv` generated with AI-scored results:
   - Ananya Shah: 8.0 (High) - Strong program management + mission alignment
   - Rohan Mehta: 5.5 (Medium) - Willing to learn, but limited experience
5. Web app started successfully on port 8501.

Sample output shows AI correctly assessed candidates on nuanced criteria beyond simple keyword matching.

## 9. How This Maps to Assignment Requirements

Requirement coverage:
1. Structured workflow thinking: implemented in deterministic processing pipeline.
2. Clear prompt/logic style: translated into explicit scoring criteria and output schema.
3. Practical AI tool usage: implemented as AI-style screening agent behavior with automatable interfaces.
4. Clear documentation: this README plus assignment document and PDF deliverables.

## 10. Current Capabilities

1. **AI-Powered Screening**: Uses OpenAI GPT-3.5-turbo for nuanced evaluation.
2. **Automatic Fallback**: Falls back to local heuristics if API is unavailable.
3. **Batch Processing**: Process 10s or 100s of applications efficiently.
4. **Interactive UI**: Real-time feedback through Streamlit web interface.
5. **Email Drafting**: Automatic email generation based on decision.
6. **Explainability**: Outputs include strengths, risk flags, and reasoning.

## 11. Suggested Next Enhancements

1. Integrate directly with Google Forms/Sheets API for automated intake.
2. Add interview scheduling integration with calendar systems.
3. Store results in a persistent database (PostgreSQL, SQLite, etc.).
4. Add reviewer override and manual scoring capability.
5. Implement batch cost tracking for OpenAI API usage.
6. Add unit tests and integration tests.
7. Support for additional LLM providers (Claude, Gemini, etc.).
8. Admin dashboard for results visualization and filtering.

## 12. API Usage Notes

- Model: `gpt-3.5-turbo` (cost-effective and fast)
- Temperature: 0.7 (balanced between creativity and consistency)
- Max tokens: 500 per request
- Fallback: Automatic local scoring if API fails

Monitor your OpenAI API usage at: https://platform.openai.com/account/usage

## 13. Quick Demo Scenario

1. Run batch command on `sample_applications.csv`:
   ```bash
   python automation.py --input sample_applications.csv --output screening_output_ai.csv
   ```

2. Open `screening_output_ai.csv` and observe:
   - High-fit candidates receive AI-justified interview recommendations
   - Lower-fit candidates receive explainable rejection reasoning

3. Launch web app and test custom candidates interactively:
   ```bash
   python -m streamlit run app.py --server.port 8501
   ```

4. Try the 3 tabs:
   - Tab 1: Single application AI evaluation
   - Tab 2: Batch CSV processing with AI
   - Tab 3: Local heuristic-based mode (for comparison)
