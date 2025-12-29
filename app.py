from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from pathlib import Path
from functools import wraps
from datetime import datetime
from werkzeug.security import generate_password_hash
import os
from sqlalchemy import func

from models import (
    db, User, Table, Category, Product, Order, OrderItem
)

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / 'cafe.db'


def create_app(config=None):
    """Flask uygulama factory fonksiyonu."""
    app = Flask(__name__)
    
    # Konfigürasyon
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'cafe-dev-secret-key-2025')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_FILE}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JSON_AS_ASCII'] = False
    
    if config:
        app.config.update(config)
    
    # Veritabanını başlat
    db.init_app(app)
    
    # ==================== YETKİLENDİRME DEKORATÖRÜ ====================
    def role_required(required_role):
        """Rol tabanlı yetkilendirme dekoratörü."""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if 'user_id' not in session:
                    flash('Lütfen giriş yapınız', 'warning')
                    return redirect(url_for('login'))
                
                user = User.query.get(session['user_id'])
                if not user:
                    session.clear()
                    return redirect(url_for('login'))
                
                # Admin her şeye erişebilir
                if user.role == 'admin' or user.role == required_role:
                    return f(*args, **kwargs)
                else:
                    flash('Bu sayfaya erişim izniniz yok', 'danger')
                    return redirect(url_for('main'))
            
            return decorated_function
        return decorator
    
    # ==================== SEED/İNİT FONKSİYONU ====================
    def init_db_with_seed():
        """Veritabanını oluştur ve seed veri ekle."""
        with app.app_context():
            db.create_all()
            
            # Admin kullanıcı ekle (varsa atlat)
            if not User.query.filter_by(username='mustafa').first():
                admin = User(username='mustafa', role='admin')
                admin.set_password('gelitekin')
                db.session.add(admin)
            
            # Test kullanıcı ekle
            if not User.query.filter_by(username='garson').first():
                staff = User(username='garson', role='staff')
                staff.set_password('garson123')
                db.session.add(staff)
            
            # Kategoriler ekle
            if Category.query.count() == 0:
                categories = [
                    Category(name='Sıcak İçecekler'),
                    Category(name='Soğuk İçecekler'),
                    Category(name='Kahveler'),
                    Category(name='Atıştırmalıklar'),
                    Category(name='Tatlılar'),
                ]
                for cat in categories:
                    db.session.add(cat)
                db.session.commit()
            
            # Ürünler ekle
            if Product.query.count() == 0:
                kahve_cat = Category.query.filter_by(name='Kahveler').first()
                icieck_cat = Category.query.filter_by(name='Sıcak İçecekler').first()
                atistirma_cat = Category.query.filter_by(name='Atıştırmalıklar').first()
                tatli_cat = Category.query.filter_by(name='Tatlılar').first()
                
                products = [
                    Product(name='Espresso', price=18.0, stock=50, category_id=kahve_cat.id),
                    Product(name='Cappuccino', price=25.0, stock=40, category_id=kahve_cat.id),
                    Product(name='Filtre Kahve', price=15.0, stock=60, category_id=kahve_cat.id),
                    Product(name='Türk Kahvesi', price=20.0, stock=45, category_id=kahve_cat.id),
                    Product(name='Çay', price=8.0, stock=100, category_id=icieck_cat.id),
                    Product(name='Simit', price=8.0, stock=100, category_id=atistirma_cat.id),
                    Product(name='Poğaça', price=12.0, stock=50, category_id=atistirma_cat.id),
                    Product(name='Pasta Dilimi', price=30.0, stock=30, category_id=tatli_cat.id),
                    Product(name='Baklava', price=25.0, stock=25, category_id=tatli_cat.id),
                ]
                for prod in products:
                    db.session.add(prod)
                db.session.commit()
            
            # Masalar ekle
            if Table.query.count() == 0:
                for i in range(1, 11):
                    table = Table(name=f'Masa {i}', status='empty', capacity=4)
                    db.session.add(table)
                db.session.commit()
    
    # ==================== ROUTE'LAR ====================
    
    @app.route('/')
    def index():
        """Başlangıç sayfası - varsa main'e, yoksa login'e yönlendir."""
        if 'user_id' in session:
            return redirect(url_for('main'))
        return redirect(url_for('login'))
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Giriş sayfası."""
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                session['user_id'] = user.id
                session['user_name'] = user.username
                session['user_role'] = user.role
                flash(f'Hoş geldiniz, {user.username}!', 'success')
                return redirect(url_for('main'))
            else:
                flash('Kullanıcı adı veya şifre yanlış', 'danger')
        
        return render_template('login.html')
    
    @app.route('/logout')
    def logout():
        """Çıkış yap."""
        session.clear()
        flash('Çıkış yapıldı', 'info')
        return redirect(url_for('login'))
    
    @app.route('/main')
    def main():
        """Ana sayfa (dashboard)."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        user = User.query.get(session['user_id'])
        open_orders = Order.query.filter_by(status='open').count()
        closed_orders = Order.query.filter_by(status='paid').count()
        total_revenue = sum(
            order.total for order in Order.query.filter_by(status='paid').all()
        )
        
        context = {
            'user': user,
            'open_orders': open_orders,
            'closed_orders': closed_orders,
            'total_revenue': total_revenue,
        }
        return render_template('main.html', **context)
    
    @app.route('/tables')
    def tables():
        """Masalar listesi ve yönetimi."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        all_tables = Table.query.all()
        tables_data = []
        
        for table in all_tables:
            open_order = Order.query.filter_by(table_id=table.id, status='open').first()
            tables_data.append({
                'id': table.id,
                'name': table.name,
                'status': table.status,
                'open_order': open_order,
            })
        
        return render_template('tables.html', tables=tables_data)
    
    @app.route('/table/<int:table_id>', methods=['GET', 'POST'])
    def table_detail(table_id):
        """Masaya sipariş ekle/görüntüle."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        table = Table.query.get_or_404(table_id)
        
        # Açık sipariş bul veya yeni oluştur
        order = Order.query.filter_by(table_id=table_id, status='open').first()
        if not order:
            user = User.query.get(session['user_id'])
            order = Order(table_id=table_id, waiter_id=user.id, status='open')
            db.session.add(order)
            db.session.commit()
            table.status = 'occupied'
            db.session.commit()
        
        if request.method == 'POST':
            product_id = request.form.get('product_id')
            qty = int(request.form.get('qty', 1))
            notes = request.form.get('notes', '')
            
            product = Product.query.get(product_id)
            if product and product.is_active:
                item = OrderItem(
                    order_id=order.id,
                    product_id=product_id,
                    qty=qty,
                    unit_price=product.price,
                    notes=notes if notes else None
                )
                db.session.add(item)
                db.session.commit()
                flash(f'{product.name} eklendi', 'success')
            
            return redirect(url_for('table_detail', table_id=table_id))
        
        products = Product.query.filter_by(is_active=True).all()
        categories = Category.query.all()
        
        return render_template(
            'table.html',
            table=table,
            order=order,
            products=products,
            categories=categories
        )
    
    @app.route('/order/<int:order_id>/item/<int:item_id>/delete', methods=['POST'])
    def delete_order_item(order_id, item_id):
        """Sipariş satırını sil."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        item = OrderItem.query.get_or_404(item_id)
        table_id = item.order.table_id
        
        db.session.delete(item)
        db.session.commit()
        
        flash('Ürün siparişten kaldırıldı', 'info')
        return redirect(url_for('table_detail', table_id=table_id))
    
    @app.route('/order/<int:order_id>/checkout', methods=['GET', 'POST'])
    def checkout(order_id):
        """Ödeme sayfası."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        order = Order.query.get_or_404(order_id)
        
        if request.method == 'POST':
            payment_method = request.form.get('payment_method', 'cash')
            amount_paid = float(request.form.get('amount_paid', 0))
            
            if amount_paid >= order.total:
                order.status = 'paid'
                order.payment_method = payment_method
                order.amount_paid = amount_paid
                order.closed_at = datetime.utcnow()
                order.table.status = 'empty'
                
                db.session.commit()
                flash('Ödeme alındı, masa temizlendi', 'success')
                return redirect(url_for('tables'))
            else:
                flash('Yetersiz miktar', 'warning')
        
        return render_template('checkout.html', order=order)
    
    @app.route('/products', methods=['GET', 'POST'])
    @role_required('admin')
    def products_list():
        """Ürün yönetimi (Admin)."""
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            price = float(request.form.get('price', 0))
            stock = int(request.form.get('stock', 0))
            category_id = request.form.get('category_id')
            
            product = Product(
                name=name,
                price=price,
                stock=stock,
                category_id=category_id if category_id else None
            )
            db.session.add(product)
            db.session.commit()
            flash(f'{name} ürünü eklendi', 'success')
            return redirect(url_for('products_list'))
        
        products = Product.query.all()
        categories = Category.query.all()
        
        return render_template('products.html', products=products, categories=categories)
    
    @app.route('/product/<int:product_id>/edit', methods=['GET', 'POST'])
    @role_required('admin')
    def edit_product(product_id):
        """Ürün düzenle (Admin)."""
        product = Product.query.get_or_404(product_id)
        
        if request.method == 'POST':
            product.name = request.form.get('name', '').strip()
            product.price = float(request.form.get('price', product.price))
            product.stock = int(request.form.get('stock', product.stock))
            product.is_active = request.form.get('is_active') == 'on'
            
            db.session.commit()
            flash('Ürün güncellendi', 'success')
            return redirect(url_for('products_list'))
        
        return render_template('edit_product.html', product=product)
    
    @app.route('/product/<int:product_id>/delete', methods=['POST'])
    @role_required('admin')
    def delete_product(product_id):
        """Ürünü sil (Admin)."""
        product = Product.query.get_or_404(product_id)
        name = product.name
        
        db.session.delete(product)
        db.session.commit()
        
        flash(f'{name} silindi', 'info')
        return redirect(url_for('products_list'))
    
    @app.route('/orders')
    @role_required('admin')
    def orders_history():
        """Sipariş geçmişi (Admin)."""
        orders = Order.query.filter_by(status='paid').order_by(Order.closed_at.desc()).all()
        
        total_revenue = sum(o.total for o in orders)
        total_count = len(orders)
        
        return render_template(
            'orders.html',
            orders=orders,
            total_revenue=total_revenue,
            total_count=total_count
        )
    
    @app.route('/ciro')
    @role_required('admin')
    def ciro():
        """Günlük, Aylık ve Yıllık Ciro Raporları."""
        # Günlük Ciro
        daily_stats = db.session.query(
            func.date(Order.closed_at).label('date'),
            func.count(Order.id).label('count'),
            func.sum(Order.amount_paid).label('total')
        ).filter(
            Order.status == 'paid'
        ).group_by(
            func.date(Order.closed_at)
        ).order_by(
            func.date(Order.closed_at).desc()
        ).all()
        
        # Aylık Ciro
        monthly_stats = db.session.query(
            func.strftime('%Y-%m', Order.closed_at).label('month'),
            func.count(Order.id).label('count'),
            func.sum(Order.amount_paid).label('total')
        ).filter(
            Order.status == 'paid'
        ).group_by(
            func.strftime('%Y-%m', Order.closed_at)
        ).order_by(
            func.strftime('%Y-%m', Order.closed_at).desc()
        ).all()

        # Yıllık Ciro
        yearly_stats = db.session.query(
            func.strftime('%Y', Order.closed_at).label('year'),
            func.count(Order.id).label('count'),
            func.sum(Order.amount_paid).label('total')
        ).filter(
            Order.status == 'paid'
        ).group_by(
            func.strftime('%Y', Order.closed_at)
        ).order_by(
            func.strftime('%Y', Order.closed_at).desc()
        ).all()
        
        return render_template('ciro.html', daily_stats=daily_stats, monthly_stats=monthly_stats, yearly_stats=yearly_stats)

    @app.route('/receipt/<int:order_id>')
    def receipt(order_id):
        """Fiş/Fatura görüntüle."""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        order = Order.query.get_or_404(order_id)
        return render_template('receipt.html', order=order)
    
    @app.route('/api/table-status/<int:table_id>')
    def api_table_status(table_id):
        """API: Masa durumunu döndür (AJAX için)."""
        table = Table.query.get_or_404(table_id)
        open_order = Order.query.filter_by(table_id=table_id, status='open').first()
        
        return jsonify({
            'id': table.id,
            'name': table.name,
            'status': table.status,
            'has_open_order': bool(open_order),
        })
    
    @app.route('/api/order-total/<int:order_id>')
    def api_order_total(order_id):
        """API: Sipariş toplam tutarı (AJAX için)."""
        order = Order.query.get_or_404(order_id)
        return jsonify({
            'order_id': order.id,
            'total': order.total,
            'item_count': len(order.items),
        })
    
    # ==================== BAŞLATMA ====================
    with app.app_context():
        db.create_all()
    
    # Dekoratörü app objesine ekle (test için)
    app.role_required = role_required
    app.init_db_with_seed = init_db_with_seed
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    # İlk çalıştırmada seed ekle
    if not DB_FILE.exists():
        app.init_db_with_seed()
        print("✓ Veritabanı oluşturuldu ve seed veri eklendi")
        print("  Giriş bilgileri:")
        print("  Admin: mustafa / gelitekin")
        print("  Garson: garson / garson123")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
