import requests
from bs4 import BeautifulSoup
import json
import os

DATA_FILE = "data_buku.json"
URL = "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"

def ambil_data_web():
    """Melakukan scraping data buku dari kategori Travel."""
    print(f"\n🔍 Mencoba mengambil data dari: {URL}")
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        response = requests.get(URL, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        books = soup.find_all('article', class_='product_pod')
        
        extracted_data = []
        for book in books:
            item = {
                "id": book.h3.a['href'].split('_')[-1].replace('/index.html', ''),
                "judul": book.h3.a['title'],
                "harga": book.find('p', class_='price_color').text.replace('Â', '').strip(),
                "status": book.find('p', class_='instock availability').text.strip()
            }
            extracted_data.append(item)
        return extracted_data
    except Exception as e:
        print(f"❌ Gagal scraping: {e}")
        return []

def scrape_dan_simpan():
    """Melakukan scrape dan menyimpannya ke JSON tanpa duplikasi."""
    hasil_scrape = ambil_data_web()
    if not hasil_scrape:
        print("⚠️ Tidak ada data yang berhasil diambil dari web.")
        return

    # Pastikan file ada sebelum dibaca
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding='utf-8') as f:
            json.dump([], f)

    try:
        with open(DATA_FILE, "r", encoding='utf-8') as f:
            data_sekarang = json.load(f)
            if not isinstance(data_sekarang, list):
                data_sekarang = []
    except json.JSONDecodeError:
        data_sekarang = []

    # Mengecek duplikasi
    judul_existing = {item.get('judul') for item in data_sekarang}
    
    count_added = 0
    for item in hasil_scrape:
        if item['judul'] not in judul_existing:
            data_sekarang.append(item)
            count_added += 1

    with open(DATA_FILE, "w", encoding='utf-8') as f:
        json.dump(data_sekarang, f, indent=4, ensure_ascii=False)

    print(f"✅ Selesai! Berhasil menambahkan {count_added} data baru dari web.")
    print(f"📊 Total data di JSON sekarang: {len(data_sekarang)}")

# Memungkinkan file ini dijalankan sendiri secara terpisah
if __name__ == "__main__":
    scrape_dan_simpan()