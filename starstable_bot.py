import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

NEWS_URL = "https://www.starstable.com/pl/news"
DAYS_LOOKBACK = 7

def fetch_updates():
    r = requests.get(NEWS_URL, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    updates = []
    for article in soup.select("article.news-card"):
        title_tag = article.select_one(".news-card__title")
        date_tag = article.select_one(".news-card__date")
        link_tag = article.find("a", href=True)
        if not title_tag or not date_tag or not link_tag:
            continue
        title = title_tag.get_text(strip=True)
        link = "https://www.starstable.com" + link_tag["href"]
        date_str = date_tag.get_text(strip=True)
        try:
            date = datetime.strptime(date_str, "%d %B %Y")
        except Exception:
            continue
        updates.append({"title": title, "date": date, "link": link})
    return updates

def make_digest(updates):
    cutoff = datetime.now() - timedelta(days=DAYS_LOOKBACK)
    recent = [u for u in updates if u["date"] >= cutoff]
    if not recent:
        return None
    message = "**🐴 Tygodniowe aktualizacje Star Stable!**\n\n"
    for u in recent:
        message += f"• **{u['title']}** – <{u['link']}>\n"
    message += "\n✨ Więcej na stronie Star Stable!"
    return message

def send_to_discord(msg):
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        print("❌ Brak ustawionego webhooka (zmienna DISCORD_WEBHOOK_URL)")
        return
    data = {"content": msg}
    r = requests.post(webhook_url, json=data)
    print("Wysłano:", r.status_code)

if __name__ == "__main__":
    updates = fetch_updates()
    digest = make_digest(updates)
    if digest:
        send_to_discord(digest)
    else:
        print("Brak nowych aktualizacji.")
