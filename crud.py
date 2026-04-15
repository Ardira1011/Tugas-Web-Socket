import json
import os
import time
import scraper # Mengimpor file scraper.py yang kita buat di atas

DATA_FILE = "data_buku.json"

def inisialisasi_file():
    """Memastikan file JSON selalu ada sebelum dibaca/ditulis."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding='utf-8') as f:
            json.dump([], f)

def load_data():
    """Memuat data dari file JSON."""
    inisialisasi_file()
    try:
        with open(DATA_FILE, "r", encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []

def save_data(data):
    """Menyimpan data ke file JSON."""
    with open(DATA_FILE, "w", encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def tambah_item(judul, harga):
    data = load_data()
    new_id = f"MANUAL-{int(time.time())}" 
    data.append({
        "id": new_id, 
        "judul": judul, 
        "harga": str(harga),
        "status": "In stock (Manual)"
    })
    save_data(data)
    print(f"✅ Item '{judul}' berhasil ditambahkan dengan ID {new_id}.")

def lihat_semua():
    data = load_data()
    if not data:
        print("📭 Tidak ada data di dalam file.")
        return
    
    print("\n--- DAFTAR BUKU ---")
    for idx, item in enumerate(data, start=1):
        print(f"{idx}. [ID: {item.get('id', 'N/A')}] {item.get('judul', 'Tanpa Judul')} | {item.get('harga', 'Tanpa Harga')} | {item.get('status', 'Tanpa Status')}")
    print(f"Total: {len(data)} buku.")

def update_item(item_id, judul_baru, harga_baru):
    data = load_data()
    for item in data:
        if str(item.get("id")) == str(item_id):
            item["judul"] = judul_baru
            item["harga"] = str(harga_baru)
            save_data(data)
            print(f"✅ Data dengan ID {item_id} berhasil diupdate.")
            return
    print("❌ ID tidak ditemukan.")

def hapus_item(item_id):
    data = load_data()
    new_data = [item for item in data if str(item.get("id")) != str(item_id)]
    
    if len(new_data) < len(data):
        save_data(new_data)
        print(f"🗑️ Buku dengan ID {item_id} berhasil dihapus.")
    else:
        print("❌ ID tidak ditemukan.")

def menu():
    inisialisasi_file()
    while True:
        print("\n=== MENU MANAJEMEN BUKU ===")
        print("1. Ambil data dari Web (Scraping)")
        print("2. Tambah buku manual")
        print("3. Lihat semua buku")
        print("4. Update data buku manual")
        print("5. Hapus buku")
        print("6. Keluar")
        
        pilih = input("Masukkan pilihan (1-6): ")
        
        if pilih == "1":
            # Memanggil fungsi dari scraper.py
            scraper.scrape_dan_simpan()
        elif pilih == "2":
            judul = input("Judul Buku: ")
            harga = input("Harga (misal: £50.00): ")
            tambah_item(judul, harga)
        elif pilih == "3":
            lihat_semua()
        elif pilih == "4":
            item_id = input("Masukkan ID buku yang ingin diupdate: ")
            judul = input("Judul baru: ")
            harga = input("Harga baru: ")
            update_item(item_id, judul, harga)
        elif pilih == "5":
            item_id = input("Masukkan ID buku yang ingin dihapus: ")
            hapus_item(item_id)
        elif pilih == "6":
            print("👋 Keluar dari program. Sampai jumpa!")
            break
        else:
            print("⚠️ Pilihan tidak valid. Silakan coba lagi.")

if __name__ == "__main__":
    menu()