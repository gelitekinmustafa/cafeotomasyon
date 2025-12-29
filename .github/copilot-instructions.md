# Cafe Otomasyon Sistemi - AI Geliştirici Yönergeleri

## Amaç
Bu dosya, AI ajanlarının **Cafe Otomasyon Sistemi** projesinde hızlıca verimli olmalarını sağlamak için proje-spesifik yönergeler içerir.

## Proje Özeti
**Teknoloji Stack:** Python 3 + Flask + Flask-SQLAlchemy + SQLite + Jinja2 + Bootstrap 5

Sunucu tarafı render (SSR) yaklaşımıyla kafe operasyonları için masa yönetimi, sipariş alma, ürün yönetimi ve ödeme işlemlerini destekleyen web uygulaması.

## Önemli Dosyalar ve Sorumlulukları

| Dosya | Amaç |
|-------|------|
| `app.py` | Flask uygulaması factory pattern (`create_app()`), tüm rotalar, seed veri |
| `models.py` | SQLAlchemy ORM modelleri: `User`, `Table`, `Product`, `Order`, `OrderItem`, `Category` |
| `templates/` | Jinja2 şablonları — `layout.html` temel, diğerleri extend eder |
| `static/style.css` | Global stiller |
| `requirements.txt` | Bağımlılıklar |

## Büyük Resim - Mimarî

### Veri Modeli
```
User (admin/staff roller)
  ↓
Order (masa → sipariş, waiter_id → garson)
  ├─ OrderItem (ürün + adet + not)
  └─ Table (masa ID)
      └─ Product (fiyat + stok + kategori)
```

### Uygulama Akışı
1. **Giriş**: `session['user_id']`, `session['user_role']` ayarlanır
2. **Masa Görüntüle** (`/tables`): Açık sipariş kontrol, durum göster
3. **Masa Detay** (`/table/<id>`): Sipariş ekle/düzenle
4. **Ödeme** (`/checkout`): Toplam hesapla, masa boşalt, paid durumuna geç
5. **Admin Panel** (`/products`, `/orders`): Yönetim fonksiyonları

### Rol Tabanlı Erişim
- **admin**: Tüm sayfalar + `/products`, `/orders`
- **staff/garson**: Masa ve sipariş yönetimi

**Dekoratör:** `@role_required('admin')` veya `@role_required('staff')`

## Proje Spesifik Kurallar

### 1. Veritabanı
- **ORM:** Flask-SQLAlchemy
- **DB:** SQLite (prod için PostgreSQL uyumlu)
- **Model Yazımı:** Tüm ilişkiler (`db.relationship`, `db.ForeignKey`) explicit olmalı
- **Varsayılan Değerler:** `default=datetime.utcnow` kullanılmalı (fonksiyon ref)

**Örnek:**
```python
class Order(db.Model):
    status = db.Column(db.String(20), default='open')
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')
```

### 2. Seed Veri (İlk Başlatma)
- DB yoksa ilk çalıştırmada `init_db_with_seed()` otomatik çağrılır
- **Demo Kullanıcılar:** mustafa/gelitekin, garson/garson123
- **Örnek Ürünler:** 5 kategori, 9 ürün
- **Masalar:** 10 adet (Masa 1 - Masa 10)

### 3. Template Yapısı
- **Base:** `layout.html` (navbar, flash messages, Bootstrap)
- **Extend:** `{% extends 'layout.html' %}` ile tüm şablonlar
- **Block:** `{% block content %}...{% endblock %}`
- **Dil:** Türkçe arayüz, emojiler ✅

**Mevcut Şablonlar:**
- `login.html` — Giriş sayfası (demo creds gösterir)
- `main.html` — Dashboard (stats)
- `tables.html` — Masalar grid
- `table.html` — Sipariş detay + ürün ekleme
- `checkout.html` — Ödeme formu
- `products.html` — CRUD (admin only)
- `edit_product.html` — Ürün düzenle
- `orders.html` — Sipariş geçmişi (admin only)
- `receipt.html` — Fiş yazdır

### 4. Rotalar & Endpoint Tasarımı
**Genel Pattern:**
```
GET  /login              — Giriş sayfası
POST /login              — Giriş işle
GET  /main               — Dashboard
GET  /tables             — Masa listesi
GET  /table/<id>         — Masa detay
POST /table/<id>         — Ürün ekle
POST /order/<id>/item/<id>/delete — Ürün kaldır
GET  /order/<id>/checkout         — Ödeme sayfası
POST /order/<id>/checkout         — Ödeme işle
GET  /products           — Ürün yönetimi (admin)
POST /products           — Ürün ekle (admin)
GET  /product/<id>/edit  — Ürün düzenle (admin)
POST /product/<id>/delete — Ürün sil (admin)
GET  /orders             — Sipariş geçmişi (admin)
GET  /receipt/<id>       — Fiş görüntüle
GET  /api/table-status/<id>      — JSON (AJAX)
GET  /api/order-total/<id>       — JSON (AJAX)
```

### 5. Oturum Yönetimi
```python
session['user_id']    # User.id
session['user_name']  # username
session['user_role']  # 'admin' | 'staff'
```

### 6. Ürünler / Order Items
- `OrderItem.notes` → "az şekerli" gibi özel notlar
- `OrderItem.status` → pending/preparing/ready/served (opsiyonel)
- `Order.total` → property, dinamik hesap: `sum(item.qty * item.unit_price)`

### 7. Ödeme & Kapanış
- `order.amount_paid` > `order.total` ise geçerli
- Ödeme alındığında: `order.status='paid'`, `table.status='empty'`, `order.closed_at=now()`

## Çalıştırma & Geliştirme

### Başlatma
```bash
pip install -r requirements.txt
python app.py
# Açılır: http://localhost:5001
```

### Seed Veri
İlk çalıştırmada otomatik. Yeniden seeding:
```python
from app import create_app
app = create_app()
app.init_db_with_seed()
```

### Test
```bash
pytest tests/
```

## Sık Yapılan Hata Yönelimleri

1. **Flask-SQLAlchemy import hatası:** `from models import db`
2. **`base.html` referansı:** Tüm şablonlar `layout.html` extend etmeli
3. **Route parametresi:** `<table_id>` (int), `.get_or_404()` kullan
4. **Session kontrol:** Her route başında `if 'user_id' not in session: redirect(url_for('login'))`
5. **Cascade delete:** OrderItem'lar otomatik silinmeli, `cascade='all, delete-orphan'` gerekli

## Kod Örnekleri

### Yeni Route Ekle
```python
@app.route('/path', methods=['GET', 'POST'])
@role_required('admin')  # Optional
def my_route():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # logic
    return render_template('template.html', data=data)
```

### Yeni Template
```html
{% extends 'layout.html' %}
{% block title %}Sayfa Başlığı{% endblock %}
{% block content %}
<h1>Başlık</h1>
<!-- Bootstrap classes -->
{% endblock %}
```

### Model Sorgusu
```python
from models import Product, Order, User
product = Product.query.get_or_404(id)
orders = Order.query.filter_by(status='open').all()
user = User.query.filter_by(username='admin').first()
```

## PR/Değişiklik Rehberi

**Atomik Commitler:**
- Bir konu = bir PR (ör. "Ürün CRUD", "Ödeme akışı", "Fiş şablonu")
- Yeni şablon ekleniyorsa ismi `snake_case.html`
- Mevcut şablonlar asla yeniden adlandırılmamalı

**Doğrulama Listesi:**
- `pip install -r requirements.txt` çalışıyor
- `python app.py` 5001'de başlıyor (DB seed otomatik)
- `/login` → demo creds çalışıyor
- `/tables` ve `/table/<id>` temel akışı manuel test edildi
- Yeni şablon mevcut layout'u kırmıyor

## İletişim & Notlar
- Türkçe UI tercih edilir
- Bootstrap 5 utility classes (`.btn-primary`, `.text-center` vb.)
- Tarih formatı: `strftime('%d.%m.%Y %H:%M')`
- Para birimi: ₺ (Türk Lirası)

---

**Son Güncelleme:** 30 Kasım 2025 — Tam SQLAlchemy + Bootstrap uygulaması
