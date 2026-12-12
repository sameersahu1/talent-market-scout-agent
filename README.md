
# Talent Market Scout Agent

An AI-powered talent market research agent built using
Python, LangGraph, LangChain and Groq.

## Problem Statement

Recruitment teams spend hours manually researching
job demand, salary ranges and required skills.

Talent Market Scout automates this process.

## Features

- Hiring request intake
- Human-in-the-loop clarification
- Real job search through Adzuna API
- Job posting deduplication
- Search expansion and retry
- Salary analysis
- Skill extraction and normalization
- Structured Pydantic output
- JSON and Markdown market reports

## Technology Stack

- Python
- LangGraph
- LangChain
- Groq API
- Adzuna API
- Pydantic
- Pandas
- Streamlit

## Installation

1. Clone the repository.
2. Create a virtual environment.
3. Install requirements.txt.
4. Configure the .env file.
5. Run the application.

## Run

streamlit run app.py

## Architecture

Explain the graph nodes, state and
conditional routing.

## Limitations

Mention missing salary data, API coverage,
skill extraction limitations and data quality.

## Future Improvements

- Better skill extraction
- Advanced salary normalization
- Parallel analysis
- Persistent user preferences
- More job data sources
