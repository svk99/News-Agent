import os
import requests
import smtplib
from email.mime.text import MIMEText
from openai import OpenAI

# --- CONFIG ---
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
EMAIL_TO = os.getenv("EMAIL_TO")

# --- GEMINI CLIENT ---
client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# --- FETCH NEWS ---
def fetch_news(query="India", num_articles=5):
    url = f"https://newsapi.org/v2/top-headlines?q={query}&apiKey={NEWS_API_KEY}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json().get("articles", [])[:num_articles]

# --- SUMMARIZE ---
def summarize(title, description):
    prompt = f"Summarize this news in short:\nTitle: {title}\nDescription: {description}"
    resp = client.chat.completions.create(
        model="gemini-2.0-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    return resp.choices[0].message.content.strip()

# --- CATEGORIZE ---
def categorize(title, description):
    categories = ["Politics", "Sports", "Technology", "Economy", "Science", "Entertainment", "Other"]
    prompt = f"Pick ONE category from {categories} for this news:\nTitle: {title}\nDescription: {description}"
    resp = client.chat.completions.create(
        model="gemini-2.0-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    cat = resp.choices[0].message.content.strip()
    return cat if cat in categories else "Other"

# --- EMAIL SENDER ---
def send_email(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_TO

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.send_message(msg)

# --- MAIN RUN ---
def run_news_agent():
    articles = fetch_news()
    if not articles:
        print("No news found.")
        return

    digest_lines = []
    for art in articles:
        title = art.get("title", "No Title")
        desc = art.get("description") or "No description available."
        url = art.get("url", "")

        summary = summarize(title, desc)
        category = categorize(title, desc)

        digest_lines.append(f"[{category}] {title}\n{url}\n{summary}\n")

    digest = "\n".join(digest_lines)
    send_email("Daily News Digest", digest)
    print("✅ Email sent successfully!")

if __name__ == "__main__":
    run_news_agent()