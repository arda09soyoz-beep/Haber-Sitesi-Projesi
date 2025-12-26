import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
import mysql.connector

app = Flask(__name__)
app.secret_key = "cok_gizli_anahtar"

# --- AYARLAR ---
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def dosya_uzantisi_kontrol(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def baglanti_kur():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="HaberSitesiDB", port=3307
    )

# --- ANASAYFA ---
@app.route('/')
def index():
    arama_kelimesi = request.args.get('q') 
    conn = baglanti_kur()
    cursor = conn.cursor(dictionary=True)
    
    if arama_kelimesi:
        sorgu = "SELECT * FROM vw_HaberDetaylari WHERE Baslik LIKE %s OR Icerik LIKE %s ORDER BY YayinTarihi DESC"
        parametreler = (f"%{arama_kelimesi}%", f"%{arama_kelimesi}%")
        cursor.execute(sorgu, parametreler)
    else:
        cursor.execute("SELECT * FROM vw_HaberDetaylari ORDER BY YayinTarihi DESC")
        
    haberler = cursor.fetchall()
    conn.close()
    return render_template('index.html', haberler=haberler)

# --- HABER DETAY ---
@app.route('/haber/<int:id>', methods=['GET', 'POST'])
def haber_detay(id):
    conn = baglanti_kur()
    cursor = conn.cursor()

    session_key = f'okundu_{id}'
    if session_key not in session:
        cursor.execute("UPDATE Haberler SET OkunmaSayisi = OkunmaSayisi + 1 WHERE HaberID = %s", (id,))
        conn.commit()
        session[session_key] = True
    
    if request.method == 'POST':
        if 'logged_in' not in session:
            flash("Yorum yapmak için giriş yapmalısınız!", "warning")
            return redirect(url_for('giris'))
        yorum = request.form['yorum']
        uye_id = session['id']
        cursor.execute("INSERT INTO Yorumlar (HaberID, UyeID, YorumMetni) VALUES (%s, %s, %s)", (id, uye_id, yorum))
        conn.commit()
        flash("Yorumunuz eklendi!", "success")
        return redirect(url_for('haber_detay', id=id))

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vw_HaberDetaylari WHERE HaberID = %s", (id,))
    haber = cursor.fetchone()
    
    cursor.execute("""
        SELECT y.YorumID, y.YorumMetni, y.Tarih, y.BegeniSayisi, y.UyeID, u.AdSoyad 
        FROM Yorumlar y 
        JOIN Uyeler u ON y.UyeID = u.UyeID 
        WHERE y.HaberID = %s 
        ORDER BY y.Tarih DESC
    """, (id,))
    yorumlar = cursor.fetchall()
    conn.close()
    return render_template('detay.html', haber=haber, yorumlar=yorumlar)

# --- YORUM BEĞENME ---
@app.route('/yorum-begen/<int:yorum_id>/<int:haber_id>')
def yorum_begen(yorum_id, haber_id):
    session_key = f'yorum_begendi_{yorum_id}'
    if session_key in session:
        flash("Bu yorumu zaten beğendiniz!", "warning")
    else:
        conn = baglanti_kur()
        cursor = conn.cursor()
        cursor.execute("UPDATE Yorumlar SET BegeniSayisi = BegeniSayisi + 1 WHERE YorumID = %s", (yorum_id,))
        conn.commit()
        conn.close()
        session[session_key] = True
        flash("Yorum beğenildi!", "success")
    return redirect(url_for('haber_detay', id=haber_id))

# --- YORUM SİLME ---
@app.route('/yorum-sil/<int:yorum_id>')
def yorum_sil(yorum_id):
    if 'logged_in' not in session:
        return redirect(url_for('giris'))
    
    conn = baglanti_kur()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM Yorumlar WHERE YorumID = %s", (yorum_id,))
    yorum = cursor.fetchone()
    
    if yorum:
        if yorum['UyeID'] == session['id']:
            cursor.execute("DELETE FROM Yorumlar WHERE YorumID = %s", (yorum_id,))
            conn.commit()
            flash("Yorumunuz silindi.", "success")
        else:
            flash("Başkasına ait bir yorumu silemezsiniz!", "danger")
            
        return redirect(url_for('haber_detay', id=yorum['HaberID']))
    
    conn.close()
    return redirect(url_for('index'))

# --- HABER EKLE ---
@app.route('/ekle', methods=['GET', 'POST'])
def ekle():
    if 'logged_in' not in session:
        return redirect(url_for('giris'))
        
    conn = baglanti_kur()
    if request.method == 'POST':
        baslik = request.form['baslik']
        icerik = request.form['icerik']
        kategori_id = request.form['kategori_id']
        resim_adi = 'varsayilan.jpg'
        if 'resim' in request.files:
            dosya = request.files['resim']
            if dosya and dosya.filename != '' and dosya_uzantisi_kontrol(dosya.filename):
                filename = secure_filename(dosya.filename)
                if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])
                dosya.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                resim_adi = filename
        
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Haberler (Baslik, Icerik, KategoriID, YazarID, Resim) VALUES (%s, %s, %s, 1, %s)", (baslik, icerik, kategori_id, resim_adi))
        conn.commit()
        conn.close()
        flash("Haber başarıyla eklendi!", "success")
        return redirect(url_for('index'))
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Kategoriler")
    kategoriler = cursor.fetchall()
    conn.close()
    return render_template('ekle.html', kategoriler=kategoriler)

# --- HABER DÜZENLEME ---
@app.route('/duzenle/<int:id>', methods=['GET', 'POST'])
def duzenle(id):
    if 'logged_in' not in session: return redirect(url_for('giris'))
    conn = baglanti_kur(); cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        cursor.execute("UPDATE Haberler SET Baslik = %s, Icerik = %s WHERE HaberID = %s", (request.form['baslik'], request.form['icerik'], id))
        conn.commit(); conn.close()
        flash("Haber güncellendi!", "success")
        return redirect(url_for('yonetim'))
    cursor.execute("SELECT * FROM Haberler WHERE HaberID = %s", (id,))
    haber = cursor.fetchone(); conn.close()
    return render_template('duzenle.html', haber=haber)

# --- DİĞERLERİ (KAYIT, GİRİŞ, PANEL) ---
@app.route('/kayit', methods=['GET', 'POST'])
def kayit():
    if request.method == 'POST':
        try:
            conn = baglanti_kur(); cursor = conn.cursor()
            cursor.execute("INSERT INTO Uyeler (AdSoyad, Email, Sifre) VALUES (%s, %s, %s)", (request.form['adsoyad'], request.form['email'], request.form['sifre']))
            conn.commit(); conn.close()
            flash("Kayıt başarılı! Giriş yapabilirsiniz.", "success"); return redirect(url_for('giris'))
        except: flash("Bu email zaten kullanılıyor!", "danger")
    return render_template('kayit.html')

@app.route('/giris', methods=['GET', 'POST'])
def giris():
    if request.method == 'POST':
        conn = baglanti_kur(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Uyeler WHERE Email=%s AND Sifre=%s", (request.form['email'], request.form['sifre']))
        uye = cursor.fetchone(); conn.close()
        if uye:
            session['logged_in']=True; session['adsoyad']=uye['AdSoyad']; session['id']=uye['UyeID']
            flash("Hoşgeldiniz!", "success"); return redirect(url_for('index'))
        else: flash("Hatalı email veya şifre!", "danger")
    return render_template('giris.html')

@app.route('/cikis')
def cikis(): session.clear(); return redirect(url_for('index'))

@app.route('/yonetim')
def yonetim():
    if 'logged_in' not in session: return redirect(url_for('giris'))
    conn = baglanti_kur(); cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Haberler ORDER BY HaberID DESC"); haberler = cursor.fetchall()
    cursor.execute("SELECT COUNT(*) as ToplamHaber, SUM(OkunmaSayisi) as ToplamOkunma FROM Haberler"); stats = cursor.fetchone()
    cursor.execute("SELECT COUNT(*) as ToplamYorum FROM Yorumlar"); yorum_stats = cursor.fetchone()
    istatistik = {'haber_sayisi': stats['ToplamHaber'], 'okunma_sayisi': stats['ToplamOkunma'] if stats['ToplamOkunma'] else 0, 'yorum_sayisi': yorum_stats['ToplamYorum']}
    conn.close(); return render_template('yonetim.html', haberler=haberler, istatistik=istatistik)

# --- SİLME (Hata veren yer burasıydı, şimdi düzelttik) ---
@app.route('/sil/<int:id>')
def sil(id):
    if 'logged_in' not in session: 
        return redirect(url_for('giris'))
    conn=baglanti_kur()
    cursor=conn.cursor() 
    cursor.execute("DELETE FROM Haberler WHERE HaberID = %s", (id,))
    conn.commit() 
    conn.close()
    return redirect(url_for('yonetim'))

if __name__ == '__main__':
    app.run(debug=True)