# Restaurant-platform (Restoran Deneyim Platformu)

Kullanıcıların restoran menüsünü inceleyebildiği, yemeklerini kendi tercihlerine göre kişiselleştirebildiği, Gel-Al siparişi oluşturabildiği ve sipariş durumunu takip edebildiği web tabanlı bir restoran deneyim platformudur.

## Temel Fonksiyonlar
1. **Menü Görüntüleme:** Menüdeki ürünlerin, açıklamaların, görsellerin ve fiyatların listelenmesi.
2. **Yemek Özelleştirme:** Ürünlere ek malzeme ekleme/çıkarma ve dinamik fiyat hesaplama.
3. **Sepet ve Gel-Al Sipariş Oluşturma:** Ürünleri sepete ekleme, miktar güncelleme ve benzersiz sipariş numarası ile sipariş oluşturma.
4. **Sipariş Takibi:** Sipariş numarası aracılığıyla siparişin güncel durumunun (Alındı, Hazırlanıyor, Hazır, Teslim Edildi) sorgulanması.

## Kullanılan Teknolojiler
- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript
- **Veritabanı:** SQLite
- **DevOps & Cloud:** Git, GitHub, GitHub Actions, Docker, Cloud Platform

## Proje Klasör Yapısı

```text
Restaurant-platform/
│
├── app.py
├── database.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
│
├── templates/
│   ├── home.html
│   ├── menu.html
│   ├── cart.html
│   └── ...
│
├── tests/
│   └── test_app.py
│
└── .github/
    └── workflows/
        └── python-tests.yml
```

Proje, Flask uygulama dosyalarını, veritabanı işlemlerini, HTML şablonlarını ve otomatik testleri ayrı bölümlerde düzenleyecek şekilde yapılandırılmıştır.
## Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.12 veya üzeri
- pip

### 1. Projeyi Klonlama

```bash
git clone https://github.com/roselbrimja/Restaurant-platform.git
cd Restaurant-platform
```

### 2. Sanal Ortam Oluşturma

```bash
python -m venv .venv
```

### 3. Sanal Ortamı Etkinleştirme

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Gerekli Paketleri Yükleme

```bash
pip install -r requirements.txt
```

### 5. Uygulamayı Başlatma

```bash
python app.py
```

Uygulama varsayılan olarak aşağıdaki adreste çalışır:

`http://127.0.0.1:5000`

### 6. Otomatik Testleri Çalıştırma

```bash
python -m unittest discover -s tests -v
```
## DevOps ve Bulut Dağıtımı

Proje geliştirme sürecinde Git ve GitHub kullanılarak sürüm kontrolü ve ekip çalışması süreçleri yönetilmiştir.

### Kullanılan DevOps Araçları

- **Git & GitHub:** Kaynak kod yönetimi, branch ve Pull Request iş akışı.
- **GitHub Actions:** Kod değişikliklerinde otomatik birim testlerinin çalıştırılması (CI Pipeline).
- **Docker:** Uygulamanın container ortamında çalıştırılması.
- **Docker Volume:** SQLite veritabanı verilerinin kalıcı olarak saklanması.
- **Render:** Uygulamanın bulut ortamında yayınlanması.

### Otomatik Test ve CI

GitHub Actions kullanılarak `main` branch'ine yönelik Pull Request ve push işlemlerinde otomatik test süreci yapılandırılmıştır.

### Canlı Uygulama

Uygulamanın yayınlanan sürümüne aşağıdaki bağlantıdan erişilebilir:

**Render URL:** https://restoran-sistemi-4iy5.onrender.com

### Health Check

Uygulamanın çalışır durumda olduğunu kontrol etmek için Health Check endpoint'i eklenmiştir:

`https://restoran-sistemi-4iy5.onrender.com/health`

Başarılı yanıt:

```json
{
  "status": "healthy"
}
```