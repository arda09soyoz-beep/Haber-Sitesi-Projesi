# 📰 Haber Sitesi Projesi (Flask & MySQL)

Bu proje, **Veritabanı Yönetim Sistemleri** dersi kapsamında geliştirilmiş dinamik bir haber yönetim sistemidir. Python (Flask) ve MySQL kullanılarak tasarlanmıştır.

## 🚀 Proje Özellikleri

* **Gelişmiş Veritabanı Mimarisi:** İlişkisel tablolar (Haberler, Üyeler, Kategoriler, Yorumlar).
* **Güvenlik:** SQL Injection önlemleri, Trigger ile silinen verilerin loglanması.
* **Transaction Yönetimi:** Veri bütünlüğünü sağlamak için güvenli silme işlemleri.
* **Stored Procedures & Views:** Karmaşık sorgular veritabanı tarafında optimize edilmiştir.
* **Kullanıcı Arayüzü:** Haber okuma, yorum yapma, beğeni sistemi ve admin paneli.

## 🛠️ Kullanılan Teknolojiler

* **Backend:** Python, Flask
* **Veritabanı:** MySQL
* **Frontend:** HTML5, CSS3, Bootstrap (Opsiyonel)
* **Araçlar:** Visual Studio Code, XAMPP (phpMyAdmin)

## 📂 Kurulum

1.  `HaberSitesi_Veritabani.sql` dosyasını phpMyAdmin üzerinden içe aktarın.
2.  Gerekli kütüphaneleri yükleyin:
    ```bash
    pip install flask mysql-connector-python
    ```
3.  `app.py` dosyasındaki veritabanı şifre ve port ayarlarını kendinize göre düzenleyin.
4.  Projeyi çalıştırın:
    ```bash
    python app.py
    ```

## 📸 Ekran Görüntüleri
*(Buraya istersen projenin çalışırken aldığı ekran görüntülerini ekleyebilirsin)*

---
**Geliştirici:** [Senin Adın Soyadın]
