# RESTORAN SİSTEMİ – Uygulama Mimarisi

## 1. Proje Genel Mimarisi

RESTORAN SİSTEMİ, Python ve Flask kullanılarak geliştirilen web tabanlı bir restoran platformudur. Uygulama, kullanıcı arayüzü, Flask uygulama katmanı ve SQLite veritabanı olmak üzere üç temel bölümden oluşmaktadır.

- **Frontend:** HTML, CSS ve JavaScript kullanılarak oluşturulmuştur. Menü görüntüleme, ürün özelleştirme, sepet işlemleri ve sipariş takibi gibi kullanıcı işlemlerini sağlar.
- **Backend:** Python ve Flask ile geliştirilmiştir. Kullanıcı isteklerini işler, uygulamanın iş mantığını yürütür ve veritabanı işlemlerini yönetir.
- **Database:** SQLite kullanılmaktadır. Restoran kategorileri, ürünler, özelleştirme seçenekleri, sepetler ve sipariş bilgileri burada saklanmaktadır.

## 2. Veritabanı Tasarımı

Projede SQLite kullanılarak toplam dokuz tablo oluşturulmuştur:

| Categories | Menü kategorilerini saklar. 
| Products | Ürün bilgilerini, fiyatlarını ve kategorilerini saklar. 
| Product_Options | Ürünlere ait ekleme ve çıkarma seçeneklerini tutar. 
| Carts | Kullanıcı sepetlerini ve oturum bilgilerini saklar. 
| Cart_Items | Sepetteki ürünleri ve miktarlarını tutar. 
| Cart_Item_Customizations | Sepetteki ürünlerin özelleştirmelerini saklar. 
| Orders | Müşteri ve sipariş bilgilerini tutar. 
| Order_Items | Sipariş içerisindeki ürünleri saklar. 
| Order_Item_Customizations | Sipariş ürünlerine ait özelleştirme bilgilerini tutar. 

## 3. Tablolar Arasındaki İlişkiler

Veritabanında tablolar arasında Foreign Key ilişkileri kullanılmıştır.

- Categories ve Products arasında bire-çok ilişki bulunmaktadır.
- Products ve Product_Options arasında bire-çok ilişki bulunmaktadır.
- Carts ve Cart_Items arasında bire-çok ilişki bulunmaktadır.
- Products ve Cart_Items arasında ilişki bulunmaktadır.
- Cart_Items ve Cart_Item_Customizations arasında bire-çok ilişki bulunmaktadır.
- Orders ve Order_Items arasında bire-çok ilişki bulunmaktadır.
- Order_Items ve Order_Item_Customizations arasında bire-çok ilişki bulunmaktadır.

Bu ilişkiler sayesinde ürün, sepet ve sipariş bilgilerinin birbiriyle bağlantılı ve düzenli şekilde saklanması sağlanmaktadır.

## 4. Veritabanı İşleyişi

Veritabanı bağlantısı `database.py` dosyasında yönetilmektedir. `get_db_connection()` fonksiyonu SQLite bağlantısını oluşturur ve Foreign Key kontrollerini etkinleştirir. `init_db()` fonksiyonu gerekli tabloları oluşturur ve kategoriler, ürünler ve özelleştirme seçenekleri için başlangıç verilerini ekler.

Docker ortamında veritabanı dosyasının kalıcılığını sağlamak amacıyla `DB_PATH` ortam değişkeni kullanılmaktadır. Böylece veritabanı, Docker Volume üzerinden saklanabilmektedir.

## 5. Uygulamanın Çalışma Akışı

Kullanıcı web arayüzü üzerinden bir işlem gerçekleştirdiğinde istek Flask uygulamasına iletilir. Flask gerekli işlemleri gerçekleştirerek SQLite veritabanından bilgi alır veya veritabanını günceller. İşlem sonucu kullanıcıya web arayüzü üzerinden gösterilir.