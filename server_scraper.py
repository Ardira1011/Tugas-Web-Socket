import socket
import threading
import json
import os
from urllib.parse import urlparse, parse_qs, unquote
import scraper # Menggunakan scraper.py milikmu

HOST = 'localhost'
PORT = 8082
DATA_FILE = "data_buku.json"

def load_books():
    if not os.path.exists(DATA_FILE): return []
    try:
        with open(DATA_FILE, "r", encoding='utf-8') as f:
            return json.load(f)
    except: return []

def save_books(books):
    with open(DATA_FILE, "w", encoding='utf-8') as f:
        json.dump(books, f, indent=4)

def generate_html(content):
    """Template dasar HTML"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sistem Manajemen Buku</title>
        <style>
            body {{ font-family: sans-serif; margin: 40px; background: #f4f7f6; }}
            .container {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background: #3498db; color: white; }}
            .btn {{ padding: 5px 10px; text-decoration: none; border-radius: 3px; color: white; font-size: 12px; }}
            .btn-add {{ background: #27ae60; padding: 10px; }}
            .btn-scrape {{ background: #8e44ad; padding: 10px; }}
            .btn-edit {{ background: #f39c12; }}
            .btn-delete {{ background: #e74c3c; }}
            form {{ margin-top: 20px; border-top: 1px solid #eee; padding-top: 20px; }}
            input {{ padding: 8px; margin-bottom: 10px; width: 200px; display: block; }}
        </style>
    </head>
    <body>
        <div class="container">
            {content}
        </div>
    </body>
    </html>
    """

def handle_client(client_socket, addr):
    try:
        request_data = client_socket.recv(4096).decode('utf-8')
        if not request_data: return
        
        # Parsing path dan query
        first_line = request_data.split('\n')[0]
        path_full = first_line.split(' ')[1]
        parsed_url = urlparse(path_full)
        path = parsed_url.path
        params = parse_qs(parsed_url.query)

        books = load_books()
        response_body = ""
        redirect = False

        # --- ROUTING LOGIC ---

        # 1. Tampilan Utama (READ)
        if path == '/':
            table_rows = ""
            for b in books:
                table_rows += f"""
                <tr>
                    <td>{b['id']}</td>
                    <td>{b['judul']}</td>
                    <td>{b['harga']}</td>
                    <td>
                        <a href="/edit-form?id={b['id']}" class="btn btn-edit">Edit</a>
                        <a href="/delete?id={b['id']}" class="btn btn-delete" onclick="return confirm('Hapus?')">Hapus</a>
                    </td>
                </tr>"""
            
            content = f"""
                <h1>📚 Manajemen Buku Ardira</h1>
                <a href="/scrape" class="btn btn-scrape">🔄 Jalankan Scraper</a>
                <a href="/add-form" class="btn btn-add">➕ Tambah Manual</a>
                <table>
                    <tr><th>ID</th><th>Judul</th><th>Harga</th><th>Aksi</th></tr>
                    {table_rows}
                </table>
            """
            response_body = generate_html(content)

        # 2. Trigger Scraper
        elif path == '/scrape':
            scraper.scrape_dan_simpan()
            redirect = True

        # 3. Form Tambah
        elif path == '/add-form':
            content = """
                <h2>Tambah Buku Baru</h2>
                <form action="/save">
                    <input name="judul" placeholder="Judul Buku" required>
                    <input name="harga" placeholder="Harga (e.g £20)" required>
                    <button type="submit">Simpan</button>
                    <a href="/">Batal</a>
                </form>
            """
            response_body = generate_html(content)

        # 4. Form Edit
        elif path == '/edit-form':
            book_id = params.get('id', [''])[0]
            book = next((b for b in books if str(b['id']) == book_id), None)
            if book:
                content = f"""
                    <h2>Edit Buku</h2>
                    <form action="/update">
                        <input type="hidden" name="id" value="{book['id']}">
                        <input name="judul" value="{book['judul']}" required>
                        <input name="harga" value="{book['harga']}" required>
                        <button type="submit">Update</button>
                        <a href="/">Batal</a>
                    </form>
                """
                response_body = generate_html(content)

        # 5. Logic Hapus (DELETE)
        elif path == '/delete':
            book_id = params.get('id', [''])[0]
            books = [b for b in books if str(b['id']) != book_id]
            save_books(books)
            redirect = True

        # 6. Logic Simpan (CREATE)
        elif path == '/save':
            judul = unquote(params.get('judul', [''])[0])
            harga = unquote(params.get('harga', [''])[0])
            new_book = {"id": str(int(os.times().elapsed * 100)), "judul": judul, "harga": harga, "status": "In Stock"}
            books.append(new_book)
            save_books(books)
            redirect = True

        # 7. Logic Update (UPDATE)
        elif path == '/update':
            book_id = params.get('id', [''])[0]
            for b in books:
                if str(b['id']) == book_id:
                    b['judul'] = unquote(params.get('judul', [''])[0])
                    b['harga'] = unquote(params.get('harga', [''])[0])
            save_books(books)
            redirect = True

        # --- KIRIM RESPONSE ---
        if redirect:
            header = "HTTP/1.1 302 Found\r\nLocation: /\r\n\r\n"
            client_socket.sendall(header.encode())
        else:
            header = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n"
            client_socket.sendall((header + response_body).encode('utf-8'))

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"🚀 Server CRUD Berjalan di http://{HOST}:{PORT}")
    
    while True:
        client, addr = server.accept()
        threading.Thread(target=handle_client, args=(client, addr)).start()

if __name__ == "__main__":
    start_server()