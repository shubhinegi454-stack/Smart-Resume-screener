"""Generates data/roles.json and data/postings.json (SAMPLE DATA: fictional companies, made-up openings).
Run:  python build_sample_data.py
The output is deterministic. Every skill used must be in skills.CANONICAL so the matcher can recognise it."""
import json
import random
from skills import CANONICAL

# (name, family, required, preferred, field, description)
ROLES = [
 # ---- Software development
 ("Python Backend Developer", "Software Development", ["Python","SQL","REST API","Git"], ["Flask","Django","FastAPI","PostgreSQL","Docker"], "computer science", "Builds server-side applications and APIs in Python and works with relational databases."),
 ("Java Backend Developer", "Software Development", ["Java","SQL","REST API","OOP","Git"], ["Spring Boot","MySQL","Docker","Data Structures","Kubernetes"], "computer science", "Develops backend services in Java, usually with Spring Boot and a relational database."),
 ("Full Stack Developer", "Software Development", ["JavaScript","HTML","CSS","React","Node.js","REST API","Git"], ["TypeScript","MongoDB","SQL","Docker","AWS"], "computer science", "Builds both the user interface and the server side of web applications."),
 ("Frontend Developer", "Software Development", ["HTML","CSS","JavaScript","React","Git"], ["TypeScript","REST API","GitHub","Agile","Jira"], "computer science", "Creates responsive user interfaces for web applications."),
 ("Node.js Backend Developer", "Software Development", ["Node.js","JavaScript","REST API","MongoDB","Git"], ["TypeScript","SQL","Docker","Redis","AWS"], "computer science", "Builds APIs and services with Node.js and document databases."),
 ("PHP Web Developer", "Software Development", ["PHP","MySQL","HTML","CSS","JavaScript"], ["Git","REST API","Linux","SQL"], "computer science", "Develops and maintains dynamic websites with PHP and MySQL."),
 ("C++ Software Engineer", "Software Development", ["C++","Data Structures","Algorithms","OOP","Git"], ["Linux","Python","SQL"], "computer science", "Writes performance-sensitive software in C++."),
 ("C# Developer", "Software Development", ["C#","OOP","SQL","Git"], ["Azure","REST API","JavaScript","Agile"], "computer science", "Builds business applications and services in C#."),
 ("Python API Developer", "Software Development", ["Python","FastAPI","REST API","SQL"], ["Flask","Docker","PostgreSQL","Redis","AWS"], "computer science", "Designs and maintains REST APIs in Python."),
 ("Software Engineer (Generalist)", "Software Development", ["Data Structures","Algorithms","OOP","Git"], ["Python","Java","SQL","GitHub","Agile"], "computer science", "Entry-level engineer who applies core computer science fundamentals across projects."),
 # ---- Data and analytics
 ("Data Analyst", "Data and Analytics", ["SQL","Excel","Python","Data Analysis","Data Visualization"], ["Pandas","NumPy","Matplotlib","Power BI","Statistics"], "computer science", "Turns raw data into findings and dashboards that support business decisions."),
 ("Junior Data Analyst", "Data and Analytics", ["Excel","SQL","Data Analysis"], ["Power BI","Python","Data Cleaning","Statistics"], "computer science", "Entry-level analyst who cleans data, builds reports and answers questions with SQL and Excel."),
 ("Business Intelligence Analyst", "Data and Analytics", ["SQL","Power BI","Data Visualization","Excel"], ["Tableau","Data Analysis","ETL","Statistics","Python"], "computer science", "Builds dashboards and reports that track business performance."),
 ("Power BI Developer", "Data and Analytics", ["Power BI","SQL","Data Visualization","ETL"], ["Excel","Database Design","Python","Azure"], "computer science", "Designs data models and Power BI reports for business teams."),
 ("Data Visualization Specialist", "Data and Analytics", ["Tableau","Power BI","Data Visualization","Data Analysis"], ["SQL","Excel","Python","Matplotlib","Statistics"], "computer science", "Creates clear charts and interactive dashboards from analysed data."),
 ("Statistical Analyst", "Data and Analytics", ["Statistics","Data Analysis","Excel","Python"], ["Pandas","NumPy","Matplotlib","Data Visualization","SQL"], "statistics", "Applies statistical methods to measure, test and explain patterns in data."),
 ("Data Quality Analyst", "Data and Analytics", ["Data Cleaning","SQL","Excel","Data Analysis"], ["Python","Pandas","Power BI","ETL"], "computer science", "Checks data for errors and inconsistencies and defines rules to keep it reliable."),
 ("Data Scientist", "Data Science", ["Python","Machine Learning","Statistics","Pandas","scikit-learn","SQL"], ["NumPy","Matplotlib","Deep Learning","Data Visualization","Spark"], "computer science", "Builds predictive models and analyses to solve business problems."),
 # ---- Data engineering and databases
 ("Data Engineer", "Data Engineering", ["Python","SQL","ETL","Database Design"], ["Spark","Kafka","AWS","Docker","Linux"], "computer science", "Builds and maintains the pipelines that move and prepare data for analysis."),
 ("Big Data Engineer", "Data Engineering", ["Spark","Hadoop","Python","SQL","ETL"], ["Kafka","AWS","Linux","Java","Docker"], "computer science", "Processes very large datasets with distributed tools such as Spark and Hadoop."),
 ("ETL Developer", "Data Engineering", ["ETL","SQL","Database Design","Data Cleaning"], ["Python","PostgreSQL","MySQL","Excel","Azure"], "computer science", "Designs jobs that extract, transform and load data between systems."),
 ("Database Developer", "Data Engineering", ["SQL","Database Design","MySQL","PostgreSQL"], ["MongoDB","Redis","SQLite","Python","ETL"], "computer science", "Designs schemas and writes queries and procedures for relational databases."),
 ("NoSQL Database Engineer", "Data Engineering", ["MongoDB","NoSQL","SQL","Database Design"], ["Redis","Python","Linux","Docker"], "computer science", "Designs and tunes document and key-value databases alongside relational ones."),
 # ---- AI and machine learning
 ("Machine Learning Engineer", "AI and Machine Learning", ["Python","Machine Learning","scikit-learn","Pandas","NumPy","Git"], ["TensorFlow","PyTorch","Docker","AWS","Deep Learning"], "computer science", "Trains, evaluates and ships machine learning models."),
 ("Junior ML Engineer", "AI and Machine Learning", ["Python","Machine Learning","Pandas","NumPy"], ["scikit-learn","Matplotlib","Statistics","Git","Deep Learning"], "computer science", "Entry-level role supporting model building, data preparation and experiments."),
 ("Deep Learning Engineer", "AI and Machine Learning", ["Python","Deep Learning","TensorFlow","PyTorch","NumPy"], ["Computer Vision","NLP","Docker","Linux","Git"], "computer science", "Builds and trains neural networks for vision, language or other tasks."),
 ("NLP Engineer", "AI and Machine Learning", ["Python","NLP","spaCy","Machine Learning"], ["Transformers","Hugging Face","PyTorch","Pandas","Git"], "computer science", "Builds systems that read and understand text, such as classifiers and information extractors."),
 ("Computer Vision Engineer", "AI and Machine Learning", ["Python","Computer Vision","Deep Learning","PyTorch"], ["TensorFlow","NumPy","Docker","C++","Linux"], "computer science", "Builds systems that understand images and video."),
 ("AI Engineer (Transformers)", "AI and Machine Learning", ["Python","Transformers","Hugging Face","PyTorch","NLP"], ["Deep Learning","Docker","REST API","FastAPI","AWS"], "computer science", "Integrates pre-trained transformer models into applications and services."),
 ("MLOps Engineer", "AI and Machine Learning", ["Python","Docker","Kubernetes","Machine Learning","Git"], ["AWS","Azure","Linux","Kafka","scikit-learn"], "computer science", "Automates the deployment, monitoring and retraining of machine learning models."),
 # ---- Cloud and DevOps
 ("DevOps Engineer", "Cloud and DevOps", ["Docker","Kubernetes","Linux","Git","AWS"], ["Azure","GCP","Python","Agile"], "computer science", "Automates building, testing and deploying software on cloud infrastructure."),
 ("AWS Cloud Engineer", "Cloud and DevOps", ["AWS","Linux","Python","Docker"], ["Kubernetes","Git","SQL","Redis"], "computer science", "Designs and runs applications on Amazon Web Services."),
 ("Azure Cloud Engineer", "Cloud and DevOps", ["Azure","Linux","Docker","Git"], ["Kubernetes","Python","SQL","C#"], "computer science", "Designs and runs applications on Microsoft Azure."),
 ("GCP Cloud Engineer", "Cloud and DevOps", ["GCP","Linux","Docker","Python"], ["Kubernetes","Kafka","SQL","Git"], "computer science", "Designs and runs applications on Google Cloud Platform."),
 ("Site Reliability Engineer", "Cloud and DevOps", ["Linux","Kubernetes","Docker","Python","Git"], ["AWS","Redis","Kafka","Agile"], "computer science", "Keeps production systems reliable through automation and monitoring."),
 ("Linux System Administrator", "Cloud and DevOps", ["Linux","Python","Git"], ["Docker","AWS","SQL","Redis"], "computer science", "Maintains and secures Linux servers and automates routine tasks."),
 # ---- Quality and delivery
 ("QA Automation Engineer", "Quality and Delivery", ["Selenium","Python","Git","Agile"], ["Java","Jira","REST API","Docker","SQL"], "computer science", "Writes automated tests that check web applications before release."),
 ("Software Test Engineer", "Quality and Delivery", ["Selenium","Jira","Agile","SQL"], ["Java","Python","Scrum","REST API"], "computer science", "Plans and runs tests, records defects and verifies fixes."),
 ("Scrum Master", "Quality and Delivery", ["Scrum","Agile","Jira"], ["Excel","Data Analysis","SQL"], "computer science", "Coaches a team in Scrum, removes blockers and tracks delivery."),
]
EXTRA_POOL = {   # extra "bonus" requirements added to mid-level openings, by family (all canonical skills)
 "Software Development": ["Docker","AWS","PostgreSQL","Agile"], "Data and Analytics": ["Python","Statistics","Tableau","ETL"],
 "Data Science": ["Deep Learning","Docker","AWS","Spark"], "Data Engineering": ["Docker","Linux","AWS","Kafka"],
 "AI and Machine Learning": ["Docker","AWS","Git","Linux"], "Cloud and DevOps": ["Azure","GCP","Python","Kubernetes"],
 "Quality and Delivery": ["Java","Docker","REST API","Python"]}
COMPANIES = [ # fictional names; industry
 ("Veridian Analytics","Analytics"),("Pinecrest Software","Software Services"),("Orbitline Technologies","Logistics Technology"),("Lumora Data","Data Services"),
 ("Quillstone Labs","Software Products"),("Bluepeak Cloud","Cloud Services"),("Hexaloom Systems","Enterprise Software"),("Cobaltway Digital","Digital Agency"),
 ("Nimbus Harbor","Cloud Services"),("Tessera Works","Software Products"),("Auralis Health Tech","Health Technology"),("Kestrel Fintech","Financial Technology"),
 ("Mosaic Learning","Education Technology"),("Driftwood Games","Gaming"),("Solace Retail Systems","Retail Technology"),("Ironvale Manufacturing Tech","Manufacturing Technology"),
 ("Gravitas Insights","Market Research"),("Paperkite Media","Media"),("Tidewater Travel Tech","Travel Technology"),("Sagebrook AgriTech","Agriculture Technology"),
 ("Vantara Telecom Solutions","Telecom"),("Emberlight Energy Systems","Energy Technology"),("Cinder & Oak Software","Software Services"),("Harborlight Insurance Tech","Insurance Technology"),
 ("Polaris Commerce","E-commerce"),("Quantico Bridge Systems","Enterprise Software"),("Juniper Row Analytics","Analytics"),("Marrow Bio Informatics","Bio Informatics"),
 ("Stellarfold AI","Artificial Intelligence"),("Redwillow Logistics","Logistics"),("Opaline Payments","Payments"),("Thistle Robotics","Robotics"),
 ("Brightmoor Public Systems","Public Sector Technology"),("Fennel Foods Digital","Food Technology"),("Copperline Networks","Networking"),("Wavecrest Mobility","Mobility Technology"),
 ("Altamira EdTech","Education Technology"),("Zephyr Quant Labs","Quantitative Research"),("Bramble Health Records","Health Technology"),("Skyforge Aerospace Software","Aerospace Software"),
 ("Moonrise Studios","Gaming"),("Cardinal Data Works","Data Services"),("Ashgrove CRM","Customer Software"),("Lantern Security Services","IT Services"),
 ("Northgate Smart Cities","Smart City Technology"),
]
CITIES = ["Bengaluru","Hyderabad","Pune","Noida","Gurugram","Mumbai","Chennai","Delhi","Dehradun","Jaipur","Ahmedabad","Kolkata","Remote (India)"]
LEVELS = [("Fresher", 0), ("Junior", 1), ("Mid-level", 2), ("Mid-level", 3)]
MODES = ["On-site", "Hybrid", "Remote"]
HEAVY = {"Python Backend Developer", "Data Analyst", "Data Scientist", "Machine Learning Engineer", "Full Stack Developer", "DevOps Engineer"}

def main():
    canon = set(CANONICAL)
    roles = []
    for name, fam, req, pref, field, desc in ROLES:
        for sname in req + pref: assert sname in canon, (name, sname)
        roles.append({"name": name, "family": fam, "required_skills": req, "preferred_skills": pref, "min_years": 0,
                      "degree_levels": ["bachelor"], "fields": [field], "description": desc})
    postings, pid = [], 1
    for ri, r in enumerate(roles):
        rnd = random.Random(1000 + ri)
        n = 5 if r["name"] in HEAVY else 4
        used = set()
        for j in range(n):
            ci = (ri * 7 + j * 11 + rnd.randrange(3)) % len(COMPANIES)
            while ci in used: ci = (ci + 1) % len(COMPANIES)
            used.add(ci)
            company, industry = COMPANIES[ci]
            level, years = LEVELS[j % len(LEVELS)]
            req = list(r["required_skills"])
            if len(req) > 4 and rnd.random() < 0.5: req.pop(rnd.randrange(len(req)))     # openings differ slightly
            pref = rnd.sample(r["preferred_skills"], k=min(len(r["preferred_skills"]), rnd.randint(2, 4)))
            if years >= 2:                                                              # senior openings ask for one more skill
                extra = [s for s in EXTRA_POOL[r["family"]] if s not in req]
                if extra: req.append(rnd.choice(extra)); pref = [s for s in pref if s not in req]
            city = rnd.choice(CITIES); mode = "Remote" if city.startswith("Remote") else rnd.choice(MODES)
            title = f'{r["name"]}' if level == "Mid-level" else f'{level} {r["name"]}'
            text = (f"{company} ({industry}, {city}, {mode}) is hiring a {title}. Required skills: {', '.join(req)}. "
                    f"Preferred skills: {', '.join(pref)}. Minimum experience: {years} years. {r['description']}")
            postings.append({"id": f"P{pid:03d}", "company": company, "industry": industry, "role": r["name"], "title": title,
                             "level": level, "city": city, "mode": mode, "min_years": years, "required_skills": req,
                             "preferred_skills": pref, "degree_levels": ["bachelor"], "fields": r["fields"], "jd_text": text})
            pid += 1
    note = "SAMPLE DATA. Companies and openings are fictional and generated for demonstration; they are not real job listings."
    json.dump({"_note": note, "roles": roles}, open("data/roles.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump({"_note": note, "postings": postings}, open("data/postings.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    used_skills = {s for r in roles for s in r["required_skills"] + r["preferred_skills"]}
    print(len(roles), "roles,", len(postings), "postings,", len({p['company'] for p in postings}), "companies;",
          "skills covered:", len(used_skills & canon), "of", len(canon), "missing:", sorted(canon - used_skills))

main()
