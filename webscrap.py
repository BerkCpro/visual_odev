import re
import requests
from bs4 import BeautifulSoup


class Job:
    def __init__(self, title, company, location, level, skills, salary, currency="", url =""):
        self.title = title
        self.company = company
        self.location = location
        self.level = level
        self.skills = skills
        self.salary = salary
        self.currency = currency
        self.url = url

    def salary_text(self):
        if self.salary:
            return f"{self.currency}{self.salary:,}"
        return "-"

    def to_dict(self):
        return {
            "Title": self.title,
            "Company": self.company,
            "Location": self.location,
            "Level": self.level,
            "Skills": self.skills,
            "Salary": self.salary,
            "Currency": self.currency,
            "URL": self.url,
        }

    @classmethod
    def from_row(cls, row):
        raw_salary = str(row.get("Salary") or "").strip()
        salary = None
        currency = ""

        if raw_salary and raw_salary != "-":
            for sym in ("$", "€", "£"):
                if sym in raw_salary:
                    currency = sym
                    break
            digits = "".join(ch for ch in raw_salary if ch.isdigit())
            if digits:
                salary = int(digits)

        title = (row.get("Title") or "").strip()
        company = (row.get("Company") or "").strip()
        location = (row.get("Location") or "").strip() or "Not specified"
        level = (row.get("Level") or "").strip() or "Mid-Level"
        skills = (row.get("Skills") or "").strip() or "General"
        url = (row.get("URL") or "").strip()

        return cls(title, company, location, level, skills, salary, currency,url)

    def __str__(self):
        sal = self.salary_text() if self.salary else "Belirtilmemiş"
        return f"{self.title} | {self.company} | {self.level} | Maaş: {sal} | {self.skills}"


class JobScraper:
    CASE_SENSITIVE = ("Go", "AI")

    KEYWORDS = [
        "Python", "JavaScript", "TypeScript", "React", "Node.js",
        "SQL", "PostgreSQL", "MongoDB", "Docker", "Kubernetes",
        "AWS", "Azure", "Linux", "Git", "Django", "Flask",
        "FastAPI", "Java", "C#", "C++", "Go", "AI",
    ]

    def __init__(self):
        self.headers = {"User-Agent": "Mozilla/5.0"}
        self.jobs = []
        self.seen = set()

    def clean(self, text):
        return " ".join(str(text or "").split())

    def detect_level(self, title):
        words = re.findall(r"[a-z]+", title.lower())
        for w in ("intern", "internship"):
            if w in words:
                return "Intern"
        for w in ("senior", "sr", "lead", "principal"):
            if w in words:
                return "Senior"
        for w in ("junior", "jr", "entry"):
            if w in words:
                return "Junior"
        return "Mid-Level"

    def has_skill(self, kw, text):
        if "." in kw:
            return kw.lower() in text.lower()

        words = re.findall(r"[\w+#]+", text)
        if kw in self.CASE_SENSITIVE:
            return kw in words

        lower_words = [w.lower() for w in words]
        return kw.lower() in lower_words

    def extract_skills(self, text):
        found = []
        for kw in self.KEYWORDS:
            if self.has_skill(kw, text):
                found.append(kw)
        return ", ".join(found) if found else "General"

    def extract_salary(self, text):
        m1 = re.search(r"([$€£])\s*(\d{2,3})[.,](\d{3})", text)
        if m1:
            currency = m1.group(1)
            amount = int(m1.group(2) + m1.group(3))
            return amount, currency

        m2 = re.search(r"(\d{2,3})[.,](\d{3})\s*([€$£])", text)
        if m2:
            amount = int(m2.group(1) + m2.group(2))
            currency = m2.group(3)
            return amount, currency

        return None, ""

    def add_job(self, title, company, location, text,url = ""):
        title = self.clean(title)
        company = self.clean(company)
        location = self.clean(location) or "Not specified"

        key = (title.lower(), company.lower())
        if not title or key in self.seen:
            return

        skills = self.extract_skills(f"{title} {text}")
        tech_words = (
            "developer", "engineer", "software", "data",
            "devops", "backend", "frontend",
        )
        is_tech_title = any(w in title.lower() for w in tech_words)

        if skills == "General" and not is_tech_title:
            return

        self.seen.add(key)
        level = self.detect_level(title)
        salary, currency = self.extract_salary(text)
        self.jobs.append(Job(title, company, location, level, skills, salary, currency, url))

    def scrape_python_org(self):
        res = requests.get("https://www.python.org/jobs/",headers=self.headers,timeout=15,)
        if res.status_code != 200:
            return

        soup = BeautifulSoup(res.text, "html.parser")
        for card in soup.select("ol.list-recent-jobs li"):
            span = card.select_one("span.listing-company-name")
            link = span.find("a") if span else None
            if not span or not span.find("a"):
                continue

            link = span.find("a")
            title = link.get_text(strip=True)
            href = link.get("href","")
            job_url = f"https://www.python.org{href}" if href.startswith("/") else href

            full_text = span.get_text(" ", strip=True)
            company = full_text.replace(title, "", 1).strip()
            if company.startswith("New "):
                company = company[4:].strip()

            loc = card.select_one("span.listing-location")
            tags = card.select_one("span.listing-job-type")
            loc_text = loc.get_text() if loc else ""
            tags_text = tags.get_text() if tags else ""

            self.add_job(title, company, loc_text, tags_text, job_url)

    def scrape_arbeitnow(self, pages):
        for page in range(1, pages + 1):
            url = f"https://www.arbeitnow.com/api/job-board-api?page={page}"
            res = requests.get(url, headers=self.headers, timeout=15)
            if res.status_code != 200:
                break

            data = res.json().get("data", [])
            for item in data:
                raw_desc = item.get("description", "")
                desc = BeautifulSoup(raw_desc, "html.parser").get_text(" ")
                tags = " ".join(item.get("tags", []))

                loc = item.get("location", "")
                if item.get("remote"):
                    loc = f"{loc} (Remote)" if loc else "Remote"

                self.add_job(
                    item.get("title"),
                    item.get("company_name"),
                    loc,
                    f"{tags} {desc}",
                    item.get("url", ""),
                )

    def scrape_all(self, pages=2):
        self.jobs = []
        self.seen = set()

        try:
            self.scrape_python_org()
        except requests.RequestException as e:
            print("python.org hatası:", e)

        try:
            self.scrape_arbeitnow(pages)
        except requests.RequestException as e:
            print("Arbeitnow hatası:", e)

        return self.jobs
