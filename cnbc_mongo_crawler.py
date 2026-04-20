import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from datetime import datetime
import logging
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cnbc_crawler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

BASE_URL = "https://www.cnbcindonesia.com"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Koneksi MongoDB
try:
    client = MongoClient("mongodb+srv://fahreziahmad_db_user:panggunggembira623@testingp2.oevybl8.mongodb.net/")
    client.admin.command('ping')
    logger.info("✅ MongoDB connection successful")
except Exception as e:
    logger.error(f"❌ MongoDB connection failed: {e}")
    exit(1)

db = client["cnbc_news"]
collection = db["environment"]
logger.info(f"Connected to database: {db.name}, collection: {collection.name}")


def get_article_links(category="news", max_links=10):
    """Ambil link artikel dari halaman kategori"""
    try:
        url = f"{BASE_URL}/{category}"
        logger.info(f"Fetching articles from: {url}")
        
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        
        soup = BeautifulSoup(res.text, "html.parser")
        
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            
            if href.startswith("/"):
                full_link = BASE_URL + href
            elif href.startswith("http"):
                full_link = href
            else:
                continue
            
            # Filter artikel
            if f"/{category}/" in full_link and full_link not in links:
                links.append(full_link)
        
        logger.info(f"✅ Found {len(links)} links")
        return links[:max_links]
    
    except Exception as e:
        logger.error(f"Error fetching links: {e}")
        return []


def scrape_article(url):
    """Scrape detail artikel dari URL"""
    try:
        logger.info(f"Scraping: {url}")
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        
        soup = BeautifulSoup(res.text, "html.parser")
        
        title = None
        try:
            title_elem = soup.find("h1")
            if title_elem:
                title = title_elem.text.strip()
        except:
            pass
        
        date = None
        try:
            date_elem = soup.find("time")
            if not date_elem:
                date_elem = soup.find("div", class_="date")
            if date_elem:
                date = date_elem.text.strip()
        except:
            pass
        
        author = None
        try:
            author_elem = soup.find("span", class_="author") or soup.find("div", class_="author")
            if author_elem:
                author = author_elem.text.strip()
        except:
            pass
        
        tags = []
        try:
            tags = [tag.text.strip() for tag in soup.find_all("a", href=lambda x: x and "/tag/" in x)]
        except:
            pass
        
        content = None
        try:
            content_elem = soup.find("div", class_="detail_text") or soup.find("article")
            if content_elem:
                content = content_elem.text.strip()
        except:
            pass
        
        thumbnail = None
        try:
            img_elem = soup.find("meta", property="og:image")
            if img_elem and "content" in img_elem.attrs:
                thumbnail = img_elem["content"]
        except:
            pass
        
        data = {
            "url": url,
            "judul": title,
            "tanggal_publish": date,
            "author": author,
            "tag_kategori": tags,
            "isi_berita": content,
            "thumbnail": thumbnail,
            "scraped_at": datetime.now()
        }
        
        if title:
            logger.info(f"✅ Scraped: {title}")
        return data
    
    except Exception as e:
        logger.error(f"Error scraping {url}: {e}")
        return None


def save_to_mongo(data):
    """Simpan artikel ke MongoDB, hindari duplikat"""
    if not data or not data.get("url"):
        return False
    
    try:
        if collection.find_one({"url": data["url"]}) is None:
            result = collection.insert_one(data)
            logger.info(f"✅ Saved: {data.get('judul', 'No title')} (ID: {result.inserted_id})")
            return True
        else:
            logger.info(f"⚠️ Already exists: {data.get('judul', 'No title')}")
            return False
    except Exception as e:
        logger.error(f"Error saving to MongoDB: {e}")
        return False


def main():
    """Main crawler function"""
    logger.info("=" * 70)
    logger.info("CNBC Indonesia Crawler - Environmental Sustainability")
    logger.info("=" * 70)
    
    try:
        count_before = collection.count_documents({})
        logger.info(f"Documents before crawl: {count_before}")
    except:
        logger.error("Cannot access collection")
        return
    
    # Crawl dari kategori news
    links = get_article_links(category="news", max_links=10)
    
    if not links:
        logger.warning("No links found!")
        return
    
    saved_count = 0
    for i, link in enumerate(links, 1):
        logger.info(f"\n[{i}/{len(links)}] Processing...")
        data = scrape_article(link)
        if save_to_mongo(data):
            saved_count += 1
        time.sleep(1)  # Delay to avoid rate limiting
    
    try:
        count_after = collection.count_documents({})
        logger.info(f"\nDocuments after crawl: {count_after}")
    except:
        pass
    
    logger.info(f"\n✅ Crawling completed! Saved {saved_count} new articles")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
