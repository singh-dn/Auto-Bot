import sqlite3
import requests
from bs4 import BeautifulSoup
from datetime import datetime

DB_PATH = "data/jobs.db"
URL = "https://internshala.com/internships"

def create_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            location TEXT,
            salary TEXT,
            apply_link TEXT,
            description TEXT,
            posted_date TEXT,
            portal TEXT
        )
    ''')
    conn.commit()
    conn.close()

def insert_jobs(jobs):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for job in jobs:
        c.execute('''
            INSERT INTO jobs (
                title, company, location, salary, apply_link, description, posted_date, portal
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job.get('title'),
            job.get('company'),
            job.get('location'),
            job.get('salary'),
            job.get('apply_link'),
            job.get('description'),
            job.get('posted_date'),
            job.get('portal', 'Internshala')
        ))
    conn.commit()
    conn.close()

def scrape_internshala():
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(URL, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch page: status code {response.status_code}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    job_cards = soup.select(".internship_meta")  # adjust based on site HTML
    jobs = []

    for card in job_cards:
        title_elem = card.select_one(".heading_4_5, .heading_4_6")
        job = {
            "title": title_elem.get_text(strip=True) if title_elem else "N/A",
            "company": (card.select_one(".company_name") or card.select_one(".company")).get_text(strip=True) if card.select_one(".company_name, .company") else "N/A",
            "location": (card.select_one(".location") or card.select_one(".state")).get_text(strip=True) if card.select_one(".location, .state") else "N/A",
            "salary": (card.select_one(".stipend") or card.select_one(".salary")).get_text(strip=True) if card.select_one(".stipend, .salary") else "N/A",
            "apply_link": (card.select_one("a")["href"] if card.select_one("a") and card.select_one("a").has_attr("href") else "N/A"),
            "description": (card.select_one(".internship_other_details") or card.select_one(".description")).get_text(strip=True) if card.select_one(".internship_other_details, .description") else "N/A",
            "posted_date": datetime.now().strftime("%Y-%m-%d"),
            "portal": "Internshala",
        }
        jobs.append(job)

    return jobs

if __name__ == "__main__":
    create_db()
    print("Database setup complete ✅")

    jobs = scrape_internshala()
    print(f"Found {len(jobs)} jobs from Internshala.")
    if jobs:
        insert_jobs(jobs)
        print("Jobs inserted into the database successfully.")
        for job in jobs[:5]:
            print(job)
    else:
        print("No jobs found — consider inspecting selectors or inspecting the fetched HTML.")
