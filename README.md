# ☕ Cafe Otomasyon Sistemi

Küçük/orta ölçekli kafe işletmeleri için Python Flask tabanlı, tam işlevli web uygulaması.

## Özellikler

✅ **Masa Yönetimi** — Masaları görüntüle, durumu takip et, sipariş aç/kapat  
✅ **Sipariş Alma** — Ürün ekle, adet ve özel notlar (ör. "az şekerli")  
✅ **Ürün Yönetimi** — CRUD işlemleri, kategorilendirme, stok takibi  
✅ **Ödeme İşlemleri** — Nakit/kart seçeneği, para üstü hesabı  
✅ **Fiş Çıktısı** — HTML tabanlı yazdırılabilir fiş  
✅ **Raporlama** — Sipariş geçmişi, günlük gelir, en çok satılan ürünler  
✅ **Rol Tabanlı Erişim** — Admin ve Garson rolleri  
✅ **Responsive UI** — Bootstrap 5 ile mobil uyumlu tasarım  

## Teknoloji Stack

- **Backend:** Python 3 + Flask + Flask-SQLAlchemy
- **Database:** SQLite (geliştirme), PostgreSQL uyumlu
- **Frontend:** Jinja2 SSR + Bootstrap 5
- **Authentication:** Session tabanlı basit giriş

## Kurulum & Çalıştırma

### 1. Gereklilikler
- Python 3.8+
- pip

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı Başlat
```bash
python app.py
```

Uygulama **http://localhost:5001** adresinde açılacak.

### 4. Demo Giriş Bilgileri
```
Admin Hesabı:
  Kullanıcı: mustafa
  Şifre: gelitekin

Garson Hesabı:
  Kullanıcı: garson
  Şifre: garson123
```

## Proje Yapısı

```
cafe/
├── app.py                  # Flask uygulaması (factory pattern)
├── models.py               # SQLAlchemy modelleri
├── requirements.txt        # Python bağımlılıkları
├── cafe.db                 # SQLite veritabanı (auto-created)
├── static/
│   └── style.css          # Global stiller
├── templates/
│   ├── layout.html        # Base template
│   ├── login.html         # Giriş sayfası
│   ├── main.html          # Dashboard
│   ├── tables.html        # Masa listesi
│   ├── table.html         # Masa detay + sipariş
│   ├── checkout.html      # Ödeme sayfası
│   ├── products.html      # Ürün yönetimi (admin)
│   ├── edit_product.html  # Ürün düzenle (admin)
│   ├── orders.html        # Sipariş geçmişi (admin)
│   └── receipt.html       # Fiş/Fatura
├── tests/                 # Unit testler (future)
└── .github/
    └── copilot-instructions.md  # AI geliştirici yönergeleri
```

## Ana Sayfalar

| URL | Açıklama | Rol |
|-----|----------|-----|
| `/login` | Giriş sayfası | Public |
| `/main` | Dashboard/Ana sayfa | Tümü |
| `/tables` | Masalar listesi | Tümü |
| `/table/<id>` | Masa detay ve sipariş | Tümü |
| `/order/<id>/checkout` | Ödeme sayfası | Tümü |
| `/receipt/<id>` | Fiş yazdır | Tümü |
| `/products` | Ürün yönetimi | Admin |
| `/orders` | Sipariş geçmişi & raporlar | Admin |

## İş Akışı

### 1. Garson: Sipariş Alma
1. Giriş yap (garson / garson123)
2. `/tables` → Masaları gör
3. Masa seç → `/table/<id>`
4. Ürün ekle (adet + özel notlar)
5. Ödeme Al → Hesabı kapat

### 2. Admin: Ürün Yönetimi
1. Giriş yap (admin / admin123)
2. `/products` → Ürün listesi
3. Yeni ürün ekle / Düzenle / Sil
4. `/orders` → Satış raporu

## Veritabanı Modelleri

### User
```python
- id (PK)
- username (unique)
- password_hash
- role ('admin' | 'staff')
```

### Table
```python
- id (PK)
- name (Masa 1, Masa 2, ...)
- status ('empty' | 'occupied' | 'open_bill')
- capacity
```

### Product
```python
- id (PK)
- name
- price
- stock
- category_id (FK)
- is_active (boolean)
```

### Order
```python
- id (PK)
- table_id (FK)
- waiter_id (FK)
- status ('open' | 'paid' | 'cancelled')
- payment_method ('cash' | 'card')
- amount_paid
- created_at
- closed_at
```

### OrderItem
```python
- id (PK)
- order_id (FK)
- product_id (FK)
- qty
- unit_price
- notes ('az şekerli' vb.)
```

## Geliştirme & Katkı

### İlk Seed Veri
İlk çalıştırmada otomatik oluşturulur:
- **Admin Kullanıcı** (password: admin123)
- **Garson Kullanıcı** (password: garson123)
- **5 Ürün Kategorisi**
- **9 Örnek Ürün**
- **10 Masa**

### Testler (Future)
```bash
pytest tests/
```

### Yeni Özellik Ekle
1. `models.py`'ye model ekle
2. `app.py`'ye route ekle
3. `templates/` içine şablon ekle
4. `.github/copilot-instructions.md` güncelle

## Hata Çözmesi

### Port 5001 Zaten Kullanımda
```bash
# Alternatif port kullan
python app.py  # app.py içinde port değiştir veya
export FLASK_PORT=5002 && python app.py
```

### Veritabanını Sıfırla
```bash
rm cafe.db
python app.py  # Yeniden seed oluşturulacak
```

### SQLAlchemy Import Hatası
`models.py` ve `app.py` doğru şekilde import yapıldığından emin ol:
```python
from models import db, User, Table, Product, Order, OrderItem
```

## Deployment

### Production (Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 'app:create_app()'
```

### PostgreSQL
`app.py` içinde DB_URI değiştir:
```python
os.environ.get('DATABASE_URL', 'postgresql://user:pass@localhost/cafe')
```

## API Endpoints (AJAX)

### Masa Durumu
```
GET /api/table-status/<table_id>
Response: { id, name, status, has_open_order }
```

### Sipariş Toplam
```
GET /api/order-total/<order_id>
Response: { order_id, total, item_count }
```

## Roadmap

- [ ] WebSocket ile gerçek zamanlı masa güncelleme
- [ ] Fotoğraflı ürün kataloğu
- [ ] Müşteri üyelik sistemi
- [ ] SMS bildirim (sipariş hazır)
- [ ] Cloud backup (AWS S3)
- [ ] Docker konteynerizasyon

## Lisans

MIT License — Açık kaynak, serbestçe kullanılabilir.

## Destek & İletişim

Sorularınız mı var?
- Issue açın: GitHub Issues
- Belgelere bakın: `.github/copilot-instructions.md`
- README.md bu dosyada devam ediyor!

---

**Geliştirici Notları:**  
Bu proje AI-friendly'dir. `.github/copilot-instructions.md` dosyasını okuyarak yeni özellik eklemek kolay hale getirilmiştir.

**Son Güncelleme:** 30 Kasım 2025

```bash
cd ~/Desktop/javasc/cafe
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.py
flask run
# veya python app.py
```

Tarayıcıda: http://127.0.0.1:5000 açın.

Varsayılan giriş: kullanıcı `Admin`, şifre `admin123`.
