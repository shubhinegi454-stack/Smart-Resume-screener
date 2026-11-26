Smart Resume Screener | AI-Powered Resume Screening & Interview Assistant

An intelligent resume screening system designed to evaluate candidate profiles against specific job descriptions, promote fairer candidate evaluation, and simplify the recruitment process.

Overview

The Smart Resume Screener is a web-based application that analyzes resumes against specific job descriptions rather than assigning generic resume quality scores.

It uses resume processing, candidate anonymization, skill extraction, and job-specific matching to provide meaningful insights into candidate suitability.

The system also supports interview preparation by generating relevant interview questions based on candidate skills and profile information.

Key Features

* Resume Parsing: Extracts relevant information from PDF, DOCX, and TXT resumes.
* Candidate Anonymization: Removes identifying information such as names, contact details, gender-related cues, and college names to reduce potential screening bias.
* Job-Specific Resume Matching: Evaluates candidates based on their relevance to a particular job description.
* Intelligent Scoring: Generates compatibility scores based on resume-job description alignment.
* Skill Extraction: Identifies relevant technical skills and competencies from candidate resumes.
* Candidate Recommendations: Helps identify candidates whose profiles align with job requirements.
* Interview Assistance: Generates relevant interview questions based on candidate skills and experience.
* Explainable Results: Provides insights into resume evaluation rather than presenting only a numerical score.

Problem Statement

Traditional resume screening can be time-consuming and may involve subjective judgments. Generic resume scoring systems often fail to consider the specific requirements of individual job roles.

This project addresses these limitations by introducing job-specific resume evaluation and candidate anonymization to support a more structured and transparent screening process.

Technology Stack

* Programming Language: Python
* Frontend: HTML, CSS
* Backend: Python-based web application
* AI/ML: NLP and semantic matching components
* Document Processing: PDF, DOCX, and TXT parsing

Refer to requirements.txt for the exact dependencies used in the project.

Project Structure

Smart-Resume-Screener/
│
├── app.py
├── anonymize.py
├── cleaning.py
├── embedder.py
├── explain.py
├── interview.py
├── matching.py
├── recommend.py
├── scoring.py
├── skills.py
│
├── templates/
├── static/
├── data/
│
├── requirements.txt
└── README.md

How It Works

1. Resume Upload: The user uploads a candidate’s resume.
2. Text Extraction: The system extracts textual information from the uploaded document.
3. Anonymization: Identifying information is removed to reduce personal-information bias.
4. Job Description Analysis: The system processes the provided job description.
5. Resume Matching: Candidate skills and qualifications are evaluated against job requirements.
6. Compatibility Scoring: A job-specific compatibility score is generated.
7. Candidate Insights: The system provides evaluation insights and relevant recommendations.
8. Interview Preparation: Relevant interview questions are generated to assist the recruitment process.

Installation and Setup

1. Clone the Repository

git clone https://github.com/shubhnegi54-stack/Smart-Resume-Screener.git

2. Navigate to the Project Directory

cd Smart-Resume-Screener/resume_screener

3. Create a Virtual Environment

python -m venv venv

4. Activate the Environment

For Windows:

venv\Scripts\activate

5. Install Dependencies

pip install -r requirements.txt

6. Run the Application

python app.py

Open the local application address displayed in your terminal.

Project Objectives

* Reduce manual effort in resume screening.
* Improve job-specific candidate evaluation.
* Promote fairer screening through candidate anonymization.
* Provide meaningful insights into candidate-job compatibility.
* Simplify interview preparation through automated question generation.

Future Enhancements

* Integration with additional resume formats.
* Advanced semantic matching techniques.
* Improved explainability of candidate evaluation.
* Enhanced recruitment analytics and reporting.
* Deployment as a scalable cloud-based application.

Important Note

This project is intended to assist resume screening and recruitment workflows. Compatibility scores should be treated as decision-support indicators rather than definitive measures of candidate suitability. Anonymization also does not guarantee the complete elimination of bias.

Author

Mihika Negi

GitHub: https://github.com/shubhnegi54-stack

⸻

⭐ If you find this project interesting, consider giving the repository a star!
