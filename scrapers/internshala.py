import requests
from bs4 import BeautifulSoup

def scrape_internshala():
    url = "https://internshala.com/internships"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Error fetching Internshala")
        return []

    soup = BeautifulSoup(response.text, "lxml")
    jobs = []

    for card in soup.select(".individual_internship"):
        title = card.select_one(".heading_4_5").get_text(strip=True)
        company = card.select_one(".company_name").get_text(strip=True)
        location = card.select_one(".location_link").get_text(strip=True)
        stipend = card.select_one(".stipend").get_text(strip=True)
        link = "https://internshala.com" + card.select_one("a")["href"]
        posted_date = card.select_one(".status-small").get_text(strip=True)
        description = card.select_one(".details").get_text(strip=True) if card.select_one(".details") else ""

        jobs.append({
            "title": title,
            "company": company,
            "location": location,
            "salary": stipend,
            "apply_link": link,
            "description": description,
            "posted_date": posted_date,
            "portal": "Internshala"
        })

    return jobs
