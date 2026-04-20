# CNBC Indonesia Environmental Sustainability Scraper

Aplikasi Python untuk crawling berita CNBC Indonesia dengan tema "Environmental Sustainability" dan menyimpan ke MongoDB Atlas.

## 📊 Status
✅ **Database**: cnbc_news (ready)  
✅ **Collection**: environment (5+ articles)  
✅ **Connection**: MongoDB Atlas aktif  
✅ **Crawling**: Running successfully

## Features
- Scraping artikel dari CNBC Indonesia
- Ekstrak data: URL, Judul, Tanggal, Author, Tag, Content, Thumbnail
- Simpan ke MongoDB Atlas dengan duplicate prevention
- Logging lengkap untuk monitoring
- Scheduled automation support

## Requirements
```
Python 3.11+
pymongo==4.6.1
requests==2.31.0
beautifulsoup4==4.12.2
lxml==4.9.3
pandas==2.2.1 (optional)
schedule==1.2.0 (optional)
```

## Instalasi
```bash
pip install -r requirements.txt
```

## Usage

### Manual Run
```bash
python cnbc_mongo_crawler.py
```

### Scheduled Run (Windows Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Name: "CNBC Crawler"
4. Trigger: Daily at 09:00 AM
5. Action: 
   - Program: `C:\Users\argob\AppData\Local\Programs\Python\Python311\python.exe`
   - Arguments: `e:\Basis data awam\Ucp1database\cnbc_mongo_crawler.py`
   - Start in: `e:\Basis data awam\Ucp1database`

## MongoDB Setup
**Database**: cnbc_news  
**Collection**: environment  
**Connection**: mongodb+srv://fahreziahmad_db_user:panggunggembira623@testingp2.oevybl8.mongodb.net/

### Check Data
```bash
# View in MongoDB Compass
- Connect to Atlas URI
- Navigate to cnbc_news > environment
- View articles

# Or query via MongoDB Shell
use cnbc_news
db.environment.find().pretty()
db.environment.countDocuments()
```

## Output Fields
- `url`: Article URL
- `judul`: Title
- `tanggal_publish`: Publication date
- `author`: Author name
- `tag_kategori`: Tags/categories array
- `isi_berita`: Full article content
- `thumbnail`: Thumbnail image URL
- `scraped_at`: Scrape timestamp

## Logs
- Console output: Real-time logging
- File log: `cnbc_crawler.log`

## Database Index (Recommended)
```javascript
// Create unique index on URL to prevent duplicates
db.environment.createIndex({ "url": 1 }, { "unique": true })
```

## Notes
- Rate limiting: 1 second delay between requests
- Auto duplicate detection via URL
- Logs saved to cnbc_crawler.log
- MongoDB connection: ~2-3 seconds per session