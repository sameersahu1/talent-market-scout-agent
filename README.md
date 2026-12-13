# Talent Market Scout Agent

An AI-powered talent market research agent built using **Python, LangGraph, LangChain, Groq and Adzuna API**.

Talent Market Scout helps recruitment teams analyse job-market trends by retrieving real job postings and generating structured insights about hiring demand, salary information and required skills.

## 1. Problem Statement

Recruitment teams often spend considerable time manually researching job markets, identifying hiring demand, comparing salary information and understanding the skills required for different roles.

Talent Market Scout aims to simplify this process through an AI-powered agent that automates job-posting retrieval, analysis and report generation.

## 2. Key Features

- **Hiring Request Intake:** Accepts job role, location and other relevant hiring requirements.
- **Human-in-the-Loop Clarification:** Identifies ambiguous requests and pauses the workflow to collect additional information from the user.
- **Real Job Search:** Retrieves job postings using the Adzuna API.
- **Job Deduplication:** Removes duplicate job postings from retrieved results.
- **Search Expansion:** Supports additional searches when the initial results are insufficient.
- **Market Analysis:** Analyses job demand, available salary information and required skills.
- **Structured Output:** Uses Pydantic models to structure and validate the market brief.
- **Report Generation:** Produces JSON and readable Markdown reports.
- **Interactive Interface:** Uses Streamlit to provide a user-friendly interface and handle clarification.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangGraph | Agent workflow and state management |
| LangChain | LLM integration and tool management |
| Groq API | Access to the language model |
| Adzuna API | Retrieval of job postings |
| Pydantic | Structured output validation |
| Pandas | Job data processing and analysis |
| Streamlit | Interactive web interface |

## 4. System Architecture

The agent follows a structured workflow:

1. **User Input:** The user submits a hiring request.
2. **Request Validation:** The agent checks whether the request contains sufficient information.
3. **Human Clarification:** If the request is ambiguous, LangGraph pauses execution using `interrupt()` and waits for user input.
4. **Workflow Resumption:** The graph resumes using `Command(resume=...)` and the same thread ID with checkpointing.
5. **Search Planning:** The agent prepares the job-search requirements.
6. **Job Retrieval:** A LangChain tool integrated with Adzuna retrieves relevant job postings.
7. **Data Processing:** Retrieved postings are processed and deduplicated.
8. **Search Evaluation:** The workflow checks whether sufficient relevant postings have been collected and can expand the search when needed.
9. **Market Analysis:** The system analyses demand, available salary information and required skills.
10. **Structured Reporting:** Pydantic validates the output, which is generated in JSON and Markdown formats.

### Workflow Overview

User Request → Validation → Clarification (if required) → Search Planning → Adzuna API → Data Processing → Market Analysis → Pydantic Output → Final Report.

## 5. Human-in-the-Loop Workflow

Human-in-the-loop functionality allows the agent to request user input whenever a hiring request is ambiguous.

For example, if a user enters "Engineer in Texas", the agent may need to know whether the requirement is for a Software Engineer, Mechanical Engineer or another engineering role.

The workflow uses:

- `interrupt()` to pause execution and request clarification.
- `Command(resume=...)` to continue execution after receiving the user's response.
- LangGraph checkpointing to preserve the paused workflow state.
- The same thread ID to resume the existing workflow.

This ensures that clarification is part of the agent workflow rather than an entirely new execution.

## 6. Project Structure

The following is an example of the project organization. Update the structure if your actual repository uses different files or folders.

```text
talent-market-scout/
│
├── app.py
├── main.py
├── graph.py
├── state.py
├── nodes.py
├── tools.py
├── prompts.py
├── schemas.py
├── config.py
│
├── services/
│   ├── __init__.py
│   ├── jobs_api.py
│   └── analysis.py
│
├── samples/
│   ├── clear_request/
│   └── ambiguous_request/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.11 or compatible version
- Git
- Groq API credentials
- Adzuna API credentials

### Step 1: Clone the repository

```bash
git clone https://github.com/sameersahu1/talent-market-scout-agent.git
cd talent-market-scout
```

### Step 2: Create a virtual environment

For Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GROQ_API_KEY=your_groq_api_key
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_API_KEY=your_adzuna_api_key

GROQ_MODEL=openai/gpt-oss-120b
ADZUNA_COUNTRY=in
```

Replace the placeholder values with your own API credentials.

**Important:** Never upload your `.env` file or API credentials to GitHub.

### Step 5: Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

## 8. Sample Runs

The `samples/` directory contains example executions of the agent.

- **Clear Request:** Demonstrates a hiring request containing sufficient information.
- **Ambiguous Request:** Demonstrates how the agent requests clarification and resumes execution.

Each sample should include the actual generated JSON report, Markdown report and run notes.

## 9. Limitations

- Salary information may not be available in every job posting.
- Job results depend on Adzuna API coverage and availability.
- Job descriptions may contain incomplete or inconsistent information.
- Skill extraction and normalization may not identify every relevant skill variation.
- Search results may vary depending on the requested role, location and available postings.
- Salary comparisons require careful handling of currencies and salary periods.

## 10. Future Improvements

- Improve skill extraction using advanced NLP techniques.
- Implement more reliable salary normalization across currencies and salary periods.
- Introduce parallel batch analysis using the LangGraph Send API.
- Add a second human approval step for search-plan validation.
- Improve API error handling and retry mechanisms.
- Implement persistent user preferences using LangGraph Store.
- Integrate additional job-posting data sources.

## 11. Conclusion

Talent Market Scout demonstrates how agentic AI workflows can support recruitment and talent-market research.

By combining LangGraph workflow orchestration, LLM-based reasoning, external job data retrieval and structured output validation, the project provides a foundation for automating important talent-market research activities.