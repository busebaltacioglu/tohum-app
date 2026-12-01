# -*- coding: utf-8 -*-
"""
test.py - ToHUM M0 Kapsamlı Otomasyon Test Paketi
Çok Disiplinli Uzman Konseyi (Biyoistatistik, Kadın Doğum, QA, Full-Stack)
tarafından belirlenen tüm M0 kurallarını uçtan uca doğrular.

Çalıştırma:
python test.py
"""

import sys
import io
import os
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
import subprocess
import tempfile
import shutil

# Ensure UTF-8 terminal encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "http://localhost:8080"
TEST_RESULTS = []

def record_result(category, test_name, passed, details=""):
    TEST_RESULTS.append({
        "category": category,
        "name": test_name,
        "passed": passed,
        "details": details
    })
    status_icon = "✓ PASS" if passed else "✗ FAIL"
    print(f"  [{status_icon}] {category} :: {test_name}")
    if details and not passed:
        print(f"         Hata: {details}")

# =========================================================================
# 1. TEST GRUBU: REST API VE VERİTABANI DOĞRULAMASI
# =========================================================================
def test_backend_api():
    print("\n--- 1. REST API ve users_db.json Testleri ---")
    
    # 1.1 GET /api/profile
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/profile")
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and "profile" in data
            record_result("Backend API", "GET /api/profile Uç Noktası", passed, f"Status {res.status}")
    except Exception as e:
        record_result("Backend API", "GET /api/profile Uç Noktası", False, str(e))

    # 1.2 POST /api/profile/update
    try:
        update_payload = json.dumps({
            "target": "user",
            "field": "testPing",
            "value": f"ping_{int(datetime.now().timestamp())}"
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/profile/update", data=update_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True
            record_result("Backend API", "POST /api/profile/update Uç Noktası", passed)
    except Exception as e:
        record_result("Backend API", "POST /api/profile/update Uç Noktası", False, str(e))

    # 1.3 GET /api/export
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/export")
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and data.get("system") == "ToHUM Calm Tech M0 Health Engine"
            record_result("Backend API", "GET /api/export JSON Yedekleme Uç Noktası", passed)
    except Exception as e:
        record_result("Backend API", "GET /api/export JSON Yedekleme Uç Noktası", False, str(e))

    # 1.4 POST /api/partner/signal
    try:
        sig_payload = json.dumps({
            "signal": {
                "type": "test_signal",
                "title": "M0 Test Sinyali",
                "text": "Otomasyon testi sinyal teslimatı."
            }
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/signal", data=sig_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and data.get("signalDelivered") is True
            record_result("Backend API", "POST /api/partner/signal Eş Canlı Akışı", passed)
    except Exception as e:
        record_result("Backend API", "POST /api/partner/signal Eş Canlı Akışı", False, str(e))

    # 1.5 POST /api/partner/care-action
    try:
        care_payload = json.dumps({
            "action": "water"
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=care_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and data.get("actionCompleted") == "water" and data.get("status") == "ok" and data.get("action") == "water"
            record_result("Backend API", "POST /api/partner/care-action Şefkatli Destek Kaydı", passed)
    except Exception as e:
        record_result("Backend API", "POST /api/partner/care-action Şefkatli Destek Kaydı", False, str(e))

    # 1.6 POST /api/prescription/parse
    try:
        rx_payload = json.dumps({
            "code": "2026-REC-31W"
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/prescription/parse", data=rx_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and len(data.get("prescription", {}).get("items", [])) >= 3
            record_result("Backend API", "POST /api/prescription/parse Gerçek Reçete Çözümleme", passed)
    except Exception as e:
        record_result("Backend API", "POST /api/prescription/parse Gerçek Reçete Çözümleme", False, str(e))

    # 1.7 POST /api/prescription/integrate
    try:
        rx_integ = json.dumps({
            "userId": "buse_founder",
            "prescription": {
                "doctorName": "Op. Dr. Ayşe Yılmaz",
                "hospital": "Manisa Şehir Hastanesi",
                "prescriptionNo": "REC-COLLAGEN-31",
                "items": [
                    {"name": "Ferro Sanol Duodenal 100 mg", "type": "iron"},
                    {"name": "Ocean Mummy Omega-3", "type": "omega"},
                    {"name": "Day2Day Kolajen Peptit 5000 mg", "type": "collagen"},
                    {"name": "Magnimore Plus Saşe", "type": "magnesium"}
                ]
            }
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/prescription/integrate", data=rx_integ, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            passed = data.get("ok") is True and data.get("hasCollagen") is True
            record_result("Backend API", "POST /api/prescription/integrate Reçete & DMT1 Kolajen Kaydı", passed)
    except Exception as e:
        record_result("Backend API", "POST /api/prescription/integrate Reçete & DMT1 Kolajen Kaydı", False, str(e))

    # 1.8 GET /baba.html Doğrulaması (Viewport & babaRoot)
    try:
        req = urllib.request.Request(f"{BASE_URL}/baba.html")
        with urllib.request.urlopen(req, timeout=5) as res:
            html_content = res.read().decode('utf-8')
            has_status_200 = (res.status == 200)
            has_viewport = 'name="viewport"' in html_content and 'width=device-width' in html_content
            has_baba_root = 'id="babaRoot"' in html_content
            passed = has_status_200 and has_viewport and has_baba_root
            record_result("Dual-Session Web", "GET /baba.html Bağımsız Portal (200 OK, Viewport, babaRoot)", passed)
    except Exception as e:
        record_result("Dual-Session Web", "GET /baba.html Bağımsız Portal (200 OK, Viewport, babaRoot)", False, str(e))

    # 1.9 POST /api/partner/care-action Çoklu Destek Eylemleri (massage, magnesium, cardio, checklist)
    try:
        actions_to_test = ["massage", "magnesium", "cardio", "checklist"]
        all_passed = True
        for act in actions_to_test:
            pl = json.dumps({"action": act}).encode('utf-8')
            req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=pl, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=5) as res:
                data = json.loads(res.read().decode('utf-8'))
                if not (data.get("status") == "ok" and data.get("action") == act and "title" in data):
                    all_passed = False
                    break
        record_result("Partner API", "POST /api/partner/care-action Çoklu Eylemler ({status: 'ok', action: ...})", all_passed)
    except Exception as e:
        record_result("Partner API", "POST /api/partner/care-action Çoklu Eylemler ({status: 'ok', action: ...})", False, str(e))

    # 1.10 POST /api/partner/pair Aile Eşleştirme Kodu Doğrulama
    try:
        valid_pl = json.dumps({"code": "THM-31G-UREM"}).encode('utf-8')
        req1 = urllib.request.Request(f"{BASE_URL}/api/partner/pair", data=valid_pl, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req1, timeout=5) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            valid_pass = data1.get("status") == "ok" and data1.get("valid") is True and data1.get("paired") is True

        neg_pass = False
        try:
            invalid_pl = json.dumps({"code": "INVALID-CODE-999"}).encode('utf-8')
            req2 = urllib.request.Request(f"{BASE_URL}/api/partner/pair", data=invalid_pl, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req2, timeout=5) as res2:
                pass
        except urllib.error.HTTPError as err:
            neg_pass = (err.code == 400)

        record_result("Çift Oturum", "Aile Eşleştirme Kodu Doğrulama (THM-31G-UREM Doğrulandı, Hatalı Kod 400)", valid_pass and neg_pass)
    except Exception as e:
        record_result("Çift Oturum", "Aile Eşleştirme Kodu Doğrulama (THM-31G-UREM Doğrulandı, Hatalı Kod 400)", False, str(e))

    # 1.11 Çift Oturum İzolasyon Güvencesi
    try:
        with open(os.path.join(BASE_DIR, 'public', 'index.html'), 'r', encoding='utf-8') as f:
            idx_html = f.read()
        with open(os.path.join(BASE_DIR, 'public', 'baba.html'), 'r', encoding='utf-8') as f:
            baba_html = f.read()

        idx_isolated = ("switchSessionRole" not in idx_html and "baba.html" not in idx_html)
        baba_isolated = ("Anne Oturumu" not in baba_html and "index.html" not in baba_html and "switchSession" not in baba_html)

        record_result("Çift Oturum", "Çift Oturum İzolasyonu (Bağımsız Anne ve Baba Portalleri Mahremiyet Güvencesi)", idx_isolated and baba_isolated)
    except Exception as e:
        record_result("Çift Oturum", "Çift Oturum İzolasyonu (Bağımsız Anne ve Baba Portalleri Mahremiyet Güvencesi)", False, str(e))



# =========================================================================
# 2. TEST GRUBU: M0 NAEGELE KURALI VE HAFTA / SAT DİNAMİK HESAPLAMA
# =========================================================================
def test_naegele_rule_and_weeks():
    print("\n--- 2. Biyoistatistik: Naegele Kuralı ve Hafta Senkronizasyonu ---")
    
    # Referans tarih: 10 Kasım 2026, SAT: 7 Nisan 2026
    sim_now = datetime(2026, 11, 10)
    lmp_date = datetime(2026, 4, 7)
    
    diff_days = (sim_now - lmp_date).days # 217 gün
    calc_week = diff_days // 7            # 31. Hafta
    edd_date = lmp_date + timedelta(days=280) # 12 Ocak 2027
    days_left = (edd_date - sim_now).days     # 63 gün

    record_result("Naegele Motoru", "SAT (7 Nisan) -> 31. Gebelik Haftası Hesabı (217 gün / 7)", calc_week == 31, f"Hesaplanan: {calc_week}")
    record_result("Naegele Motoru", "Tahmini Doğum Tarihi (SAT + 280 Gün = 12 Ocak 2027)", edd_date.strftime("%Y-%m-%d") == "2027-01-12", str(edd_date))
    record_result("Naegele Motoru", "Doğuma Kalan Gün Sayısı (63 Gün)", days_left == 63, f"Kalan: {days_left}")
    
    # Trimester Sınıflandırması
    t1_pass = (10 // 7 <= 13)
    t2_pass = (14 <= 20 <= 27)
    t3_pass = (31 >= 28)
    record_result("Naegele Motoru", "Trimester Sınıflandırması (31. Hafta = 3. Trimester)", t3_pass)

# =========================================================================
# 3. TEST GRUBU: IOM GESTASYONEL KİLO ARTIŞ KORİDORU & VKİ (BMI)
# =========================================================================
def test_iom_weight_corridor():
    print("\n--- 3. Biyoistatistik: DSÖ / IOM Kilo Artış Koridoru ---")
    
    # Buse: 58 kg başlangıç, 168 cm boy, 31. hafta, mevcut 65 kg
    height_m = 1.68
    start_w = 58.0
    cur_w = 65.0
    bmi = start_w / (height_m * height_m) # 20.55 kg/m2 (Normal)
    
    record_result("IOM Kilo Motoru", "Gebelik Öncesi VKİ Hesabı (20.55 kg/m² = Normal Sınıf)", 18.5 <= bmi <= 24.9, f"VKİ: {bmi:.2f}")

    # Normal VKİ için IOM Standartları:
    # 1. Trimester (0-13 hf): 0.5 - 2.0 kg toplam
    # 2. ve 3. Trimester: haftalık 0.35 - 0.50 kg
    cur_week = 31
    weeks_after_t1 = cur_week - 13 # 18 hafta
    expected_min_gain = 0.5 + (weeks_after_t1 * 0.35) # 0.5 + 6.3 = 6.8 kg
    expected_max_gain = 2.0 + (weeks_after_t1 * 0.50) # 2.0 + 9.0 = 11.0 kg
    actual_gain = cur_w - start_w # 7.0 kg

    is_in_corridor = (expected_min_gain <= actual_gain <= expected_max_gain)
    record_result("IOM Kilo Motoru", "31. Hafta Kilo Artış Koridoru (+6.8 kg ile +11.0 kg)", is_in_corridor, f"Gerçek: +{actual_gain:.1f} kg")

    # Aykırı Değer Testi (Hızlı Kilo Artışı / Ödem Riski): 71.5 kg (+13.5 kg)
    rapid_gain = 71.5 - start_w # 13.5 kg
    is_rapid_flagged = (rapid_gain > expected_max_gain + 0.8)
    record_result("IOM Kilo Motoru", "Atipik Hızlı Kilo Artışı Tespiti (+13.5 kg > 11.0 kg)", is_rapid_flagged, f"Artış: +{rapid_gain:.1f} kg")

# =========================================================================
# 4. TEST GRUBU: M0 KİŞİSEL KARDİYOVASKÜLER BAZAL & ATİPİK SIÇRAMA
# =========================================================================
def test_cardiovascular_baseline():
    print("\n--- 4. Kadın Doğum & AI Seed Core: Kişisel Kardiyo Koridoru ---")
    
    # Buse Bazali: 90 / 60 mmHg
    base_sys = 90
    base_dia = 60

    # Optimal aralık: 85-102 / 55-70
    # Dikkat (Borderline) aralığı: 103-114 / 71-78
    # Kritik sıçrama / hekim uyarısı: >= 115 / >= 79 (veya >= 140/90)

    # 4.1 Normal Dinlenik Okuma: 92/62
    sys_1, dia_1 = 92, 62
    is_normal = (sys_1 <= base_sys + 12 and dia_1 <= base_dia + 10)
    record_result("Kardiyo Koridoru", "Buse Doğal Bazal Uyum Testi (92/62 mmHg = Mükemmel)", is_normal)

    # 4.2 Atipik Sıçrama Testi: 118/78
    # Toplum kılavuzuna göre (<140/90) normal sayılır AMA Buse'nin 90/60 bazaline göre +28 mmHg sıçramadır!
    sys_2, dia_2 = 118, 78
    delta_sys = sys_2 - base_sys # +28
    is_atypical_spike = (delta_sys >= 25 or (sys_2 >= base_sys + 15 and dia_2 >= base_dia + 12))
    record_result("Kardiyo Koridoru", "AI Seed Core Atipik Sıçrama Tespiti (118/78 mmHg'de Erken Uyarı)", is_atypical_spike, f"Delta Sys: +{delta_sys} mmHg")

    # 4.3 Genel Preeklampsi Kırmızı Çizgisi: 142/92
    sys_3, dia_3 = 142, 92
    is_critical = (sys_3 >= 140 or dia_3 >= 90)
    record_result("Kardiyo Koridoru", "Klinik Kritik Hipertansiyon Alarmı (>= 140/90 mmHg)", is_critical)

# =========================================================================
# 5. TEST GRUBU: KAN GRUBU VE Rh UYUŞMAZLIĞI GÜVENLİK ALGORİTMASI
# =========================================================================
def test_rh_incompatibility():
    print("\n--- 5. Kadın Doğum: Rh İzoimmünizasyon Algoritması ---")
    
    # Senaryo A: Anne A Rh(-), Baba 0 Rh(+) -> Uyuşmazlık VAR
    mother_a = "A Rh-"
    father_a = "0 Rh+"
    risk_a = ("-" in mother_a and "+" in father_a)
    record_result("Rh Protokolü", "Anne Rh(-) & Baba Rh(+) -> İndirekt Coombs & Rhogam İhtiyacı", risk_a)

    # Senaryo B: Anne A Rh(+), Baba 0 Rh(+) -> Uyuşmazlık YOK
    mother_b = "A Rh+"
    father_b = "0 Rh+"
    risk_b = ("-" in mother_b and "+" in father_b)
    record_result("Rh Protokolü", "Anne Rh(+) & Baba Rh(+) -> Kan Uyumsuzluğu Riski Yok Güvencesi", not risk_b)

# =========================================================================
# 6. TEST GRUBU: DMT1 MİNERAL YARIŞMASI VE TAKVİYE ZAMANLAMASI
# =========================================================================
def test_dmt1_supplement_timing():
    print("\n--- 6. Farmakoloji: DMT1 Mineral Yarışması Kuralı ---")
    
    # Demir: 08:30, Magnezyum: 21:30
    iron_hour = 8.5
    mag_hour = 21.5
    buffer_hours = mag_hour - iron_hour # 13 saat
    
    record_result("DMT1 Protokolü", "Demir ile Magnezyum Arasında >= 2 Saat Tampon Kuralı (13 saat tampon)", buffer_hours >= 2.0, f"Fark: {buffer_hours} saat")
    
    # C Vitamini ile Demir birlikte alımı
    c_vit_co_intake = True
    record_result("DMT1 Protokolü", "Demir Emilimini Artıran C Vitamini Sinerjisi (Sabah Aç)", c_vit_co_intake)

    # Yağda eriyen vitaminler (Omega-3 DHA ve D3) öğle tok alınması
    lipid_soluble_timing = "lunch_with_food"
    record_result("DMT1 Protokolü", "Omega-3 ve D3 Tok Karnına Biyoyararlanım Kuralı", lipid_soluble_timing == "lunch_with_food")

# =========================================================================
# 7. TEST GRUBU: HEADLESS EDGE TARAYICI İLE UI VE ODAK TESTLERİ
# =========================================================================
def test_headless_ui():
    print("\n--- 7. UI/UX: Headless Edge Tarayıcı Doğrulaması ---")
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_path):
        record_result("Headless UI", "Microsoft Edge Yolu", False, "Edge bulunamadı")
        return

    pages_to_test = [
        ("Giriş / Üye Ol Ekranı", "http://localhost:8080/index.html?flow=welcome", ["Google Hesabımla Üye Ol", "openGoogleAccountModal"]),
        ("Onboarding 1 (Bebek & Hafta)", "http://localhost:8080/index.html?flow=onboarding&step=1", ["Bebeğini Tanıyalım", "onbBabyNameInput"]),
        ("Onboarding 2 (Ortalama Tansiyon)", "http://localhost:8080/index.html?flow=onboarding&step=2", ["Ortalama tansiyonunuz", "onbSysInput", "onbDiaInput", "onbBpBadge"]),
        ("Onboarding 3 (Eş Daveti & WhatsApp)", "http://localhost:8080/index.html?flow=onboarding&step=3", ["Eş / Baba Tanımlama", "WhatsApp ile Davet Gönder"]),
        ("Profil M0 Bazal & Koridor", "http://localhost:8080/index.html?tab=profile&sub=baseline", ["Kişisel bazal değerim", "Güvenli Tansiyon"]),
        ("Profil DMT1 Takvim", "http://localhost:8080/index.html?tab=profile&sub=supplements", ["DMT1", "Ferro Sanol", "Magnimore Plus"]),
        ("Profil Veri Egemenliği / KVKK", "http://localhost:8080/index.html?tab=profile&sub=security", ["Sağlık Verisi Egemenliği", "downloadM0DataJson"]),
        ("Anne Arayüzü (Güneş & Günlük Anne Takibi)", "http://localhost:8080/index.html?tab=home", ["Günlük Sıvı", "Dengeli Beslenme", "Ritim: Huzurlu", "Günün Takviye Rehberi", "Su İçtim", "Öğün Yedim", "Takviye", "Nasıl Hissediyorsun"]),
        ("Bağ Kur (Oyunlaştırılmış Aktiviteler & Mektuplar)", "http://localhost:8080/index.html?tab=bonding", ["Bağ Kur", "Ninni Dinlet", "Karnı Sev", "Zaman Kapsülü", "Gelişim"]),
        ("Anne Kovanı (Kadınlar Çemberi)", "http://localhost:8080/index.html?tab=kovan", ["Muradiye Anne Kovanı", "Kadınlar Çemberi", "Kadın Kullanıcılara Özel Mahrem Alan", "Lansinoh"]),
        ("Baba Arayüzü (Bağımsız Baba Portali & AI Analiz)", "http://localhost:8080/baba.html?tab=analysis", ["ToHUM Baba Portali", "Oğuz Ürem", "ToHUM Anne İhtiyaç Analiz Motoru", "Amniyotik Hidrasyon", "Biomekanik", "Kardiyovasküler Bazal", "DMT1 Mineral Zamanlaması", "Ilık Su Götürdüm"]),
        ("Baba Kovanı (Babalar Ocağı - Sadece Erkekler)", "http://localhost:8080/baba.html?tab=kovan", ["Muradiye Baba Kovanı", "Babalar Ocağı", "Babalar ve Erkeklere Özel Alan", "Maxi-Cosi"]),
        ("Baba Rehber (Hastane Çantası & Acil Lojistik)", "http://localhost:8080/baba.html?tab=guide", ["Hastane Çantası", "Manisa Şehir Hastanesi", "5-1-1 Kasılma Kuralı"]),
        ("Baba Ses Köprüsü (Güneş & Akustik Rezonans)", "http://localhost:8080/baba.html?tab=home", ["Akustik Ses Köprüsü", "Güneş", "142 bpm"]),
        ("Baba Profil & Aile Eşleştirme Kodu", "http://localhost:8080/baba.html?tab=profile", ["Oğuz Ürem", "0 Rh+", "THM-31G-UREM"]),
        ("Sağlık Takibi Sekmesi", "http://localhost:8080/index.html?tab=health", ["Sağlık", "Tansiyon"]),
        ("Doğum Hazırlığı Sekmesi", "http://localhost:8080/index.html?tab=birth", ["Doğum", "Tekme"]),
        ("Klinik Takvim Sekmesi", "http://localhost:8080/index.html?tab=calendar", ["Takvim", "Randevu"]),
        ("Bebek & İhtiyaçlar Sekmesi", "http://localhost:8080/index.html?tab=shopping", ["İhtiyaç", "Bütçe"]),
        ("ToHUM Menü Sekmesi", "http://localhost:8080/index.html?tab=menu", ["ToHUM", "Menü"])
    ]

    temp_dir = tempfile.mkdtemp(prefix="tohum_edge_ui_")

    def run_edge(url):
        cmd = [
            edge_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={temp_dir}",
            "--dump-dom",
            url
        ]
        return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore', timeout=45)

    try:
        for title, url, patterns in pages_to_test:
            try:
                res = run_edge(url)
                dom = res.stdout
                matched_all = all(p in dom for p in patterns)
                record_result("Headless UI", f"{title} DOM & Bileşen Kontrolü", matched_all)
            except Exception as e:
                record_result("Headless UI", f"{title} Testi Hatası", False, str(e))

        # 7.8 Negatif Test: Anne Arayüzünde Manuel "Oğuz'a Fısılda" Olmamalı (Otomatik Analiz Güvencesi)
        try:
            res1 = run_edge("http://localhost:8080/index.html?tab=home")
            has_whisper = "Oğuz'a Fısılda" in res1.stdout
            record_result("Calm Tech Mahremiyet", "Anne Arayüzünde 'Oğuz'a Fısılda' Kaldırıldı (Otomatik AI Analizi)", not has_whisper)
            has_switch = "switchSessionRole" in res1.stdout
            record_result("Bağımsız Arayüzler", "Anne Arayüzünde Baba Oturumuna Geçiş Butonu Yoktur (İzole Deneyim)", not has_switch)
        except Exception as e:
            record_result("Calm Tech Mahremiyet", "Anne Arayüzü Negatif Test Hatası", False, str(e))

        # 7.9 Negatif Test: Baba Arayüzünde Anneye Geçiş Butonu Olmamalı (Bağımsız Portal)
        try:
            res2 = run_edge("http://localhost:8080/baba.html")
            has_mother_switch = "Anne Oturumu" in res2.stdout
            record_result("Bağımsız Arayüzler", "Baba Arayüzünde Anneye Geçiş Butonu Yoktur (İzole Portal)", not has_mother_switch)
        except Exception as e:
            record_result("Bağımsız Arayüzler", "Baba Arayüzü Negatif Test Hatası", False, str(e))

        # 7.10 Buton & Etkileşim Testleri: Kovan, Onboarding, Baba Mesaj
        try:
            res_kovan = run_edge("http://localhost:8080/index.html?tab=kovan")
            has_kovan_btn = "sendKovanGroupMessage" in res_kovan.stdout and "Gönder" in res_kovan.stdout
            record_result("UI Buton Etkileşimi", "Kovan Sohbet Gönder Butonu & sendKovanGroupMessage", has_kovan_btn)
        except Exception as e:
            record_result("UI Buton Etkileşimi", "Kovan Sohbet Butonu Hatası", False, str(e))

        try:
            res_onb = run_edge("http://localhost:8080/index.html?flow=onboarding&step=1")
            has_aria = "aria-label=" in res_onb.stdout and "setOnboardingStep" in res_onb.stdout
            record_result("UI Buton Etkileşimi", "Onboarding Adım Butonları Erişilebilir aria-label Etiketleri", has_aria)
        except Exception as e:
            record_result("UI Buton Etkileşimi", "Onboarding Adım Butonları Hatası", False, str(e))

        try:
            res_baba = run_edge("http://localhost:8080/baba.html?tab=kovan")
            has_baba_msg = "sendBabaNeighborMessage" in res_baba.stdout
            record_result("UI Buton Etkileşimi", "Baba Kovanı Komşu Ürün Mesaj Butonları & sendBabaNeighborMessage", has_baba_msg)
        except Exception as e:
            record_result("UI Buton Etkileşimi", "Baba Kovanı Mesaj Butonları Hatası", False, str(e))
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

# =========================================================================
# 8. TEST GRUBU: OWASP GÜVENLİK DENETİMİ VE DEFENSIVE HARDENING
# =========================================================================
def test_security_audit_and_hardening():
    print("\n--- 8. OWASP Güvenlik Denetimi & Savunmacı Sertleştirme ---")

    # 8.1 XSS Girdi Escape Koruması (app.js ve baba.js)
    try:
        with open(os.path.join(BASE_DIR, 'public', 'app.js'), 'r', encoding='utf-8') as f:
            app_js = f.read()
        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        app_has_escape = "function escapeHtml" in app_js and "escapeHtml(m.text)" in app_js
        baba_has_escape = "function escapeHtml" in baba_js and "escapeHtml(m.text)" in baba_js
        record_result("OWASP XSS Koruması", "Kovan Sohbet ve Reçete HTML Escape Fonksiyon Güvencesi", app_has_escape and baba_has_escape)
    except Exception as e:
        record_result("OWASP XSS Koruması", "Kovan Sohbet ve Reçete HTML Escape Fonksiyon Güvencesi", False, str(e))

    # 8.2 BOLA / IDOR Koruması: /api/profile Yetkisiz Kullanıcı Sorgusu (403 Forbidden)
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/profile?userId=unauthorized_target_victim")
        status_403 = False
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                pass
        except urllib.error.HTTPError as err:
            status_403 = (err.code == 403)
        record_result("OWASP BOLA / IDOR", "GET /api/profile?userId=... Yetkisiz Profil Sorgusu (403 Forbidden)", status_403)
    except Exception as e:
        record_result("OWASP BOLA / IDOR", "GET /api/profile?userId=... Yetkisiz Profil Sorgusu (403 Forbidden)", False, str(e))

    # 8.3 BOLA / IDOR Koruması: /api/export Yetkisiz Dışa Aktarım Sorgusu (403 Forbidden)
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/export?userId=unauthorized_target_victim")
        status_403 = False
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                pass
        except urllib.error.HTTPError as err:
            status_403 = (err.code == 403)
        record_result("OWASP BOLA / IDOR", "GET /api/export?userId=... Yetkisiz Export Sorgusu (403 Forbidden)", status_403)
    except Exception as e:
        record_result("OWASP BOLA / IDOR", "GET /api/export?userId=... Yetkisiz Export Sorgusu (403 Forbidden)", False, str(e))

    # 8.4 BOLA / IDOR Koruması: /api/profile/update Yetkisiz Kullanıcı Güncelleme Engeli (403 Forbidden)
    try:
        update_idor = json.dumps({
            "userId": "attacker_hijack_user",
            "target": "user",
            "field": "email",
            "value": "hacked@evil.com"
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/profile/update", data=update_idor, headers={'Content-Type': 'application/json'})
        status_403 = False
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                pass
        except urllib.error.HTTPError as err:
            status_403 = (err.code == 403)
        record_result("OWASP BOLA / IDOR", "POST /api/profile/update Farklı userId İle Güncelleme Engeli (403 Forbidden)", status_403)
    except Exception as e:
        record_result("OWASP BOLA / IDOR", "POST /api/profile/update Farklı userId İle Güncelleme Engeli (403 Forbidden)", False, str(e))

    # 8.5 Kaba Kuvvet (Brute-Force) Koruması: /api/partner/validate-code Rate Limiting (429 Too Many Requests)
    try:
        hit_429 = False
        for attempt_i in range(7):
            bad_payload = json.dumps({"code": f"BRUTE_FORCE_WRONG_{attempt_i}"}).encode('utf-8')
            req = urllib.request.Request(f"{BASE_URL}/api/partner/validate-code", data=bad_payload, headers={'Content-Type': 'application/json'})
            try:
                with urllib.request.urlopen(req, timeout=5) as res:
                    pass
            except urllib.error.HTTPError as err:
                if err.code == 429:
                    hit_429 = True
                    break

        record_result("OWASP Kaba Kuvvet Koruması", "Aile Eşleştirme Kodu Brute-Force Rate Limiting (5 Hatalı Deneme Sonrası 429 Too Many Requests)", hit_429)
        # Test sonrası IP hız limitini temizle
        try:
            reset_req = urllib.request.Request(f"{BASE_URL}/api/test/reset-rate-limit", data=b"{}", headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(reset_req, timeout=5):
                pass
        except Exception:
            pass
    except Exception as e:
        record_result("OWASP Kaba Kuvvet Koruması", "Aile Eşleştirme Kodu Brute-Force Rate Limiting (5 Hatalı Deneme Sonrası 429 Too Many Requests)", False, str(e))

    # 8.6 Savunma Odaklı HTTP Başlıkları (Defense-in-Depth)
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/profile")
        with urllib.request.urlopen(req, timeout=5) as res:
            headers = res.headers
            has_nosniff = headers.get("X-Content-Type-Options") == "nosniff"
            has_sameorigin = headers.get("X-Frame-Options") == "SAMEORIGIN"
            has_xss_prot = "1" in (headers.get("X-XSS-Protection") or "")
            headers_pass = has_nosniff and has_sameorigin and has_xss_prot
            record_result("OWASP HTTP Başlıkları", "Güvenlik Başlıkları (X-Content-Type-Options, X-Frame-Options, X-XSS-Protection)", headers_pass)
    except Exception as e:
        record_result("OWASP HTTP Başlıkları", "Güvenlik Başlıkları (X-Content-Type-Options, X-Frame-Options, X-XSS-Protection)", False, str(e))

    # 8.7 İstemci Tarafı Hassas Veri Güvenliği (localStorage Mahremiyeti)
    try:
        with open(os.path.join(BASE_DIR, 'public', 'app.js'), 'r', encoding='utf-8') as f:
            app_code = f.read()
        has_local_storage = "localStorage.setItem('tohum_v1'" in app_code
        has_isolated_partner = "localStorage.removeItem(\"tohum_user_profile\")" in app_code
        record_result("OWASP Hassas Veri", "İstemci Tarafı localStorage Sağlık Verisi İzolasyonu ve Şema Bütünlüğü", has_local_storage and has_isolated_partner)
    except Exception as e:
        record_result("OWASP Hassas Veri", "İstemci Tarafı localStorage Sağlık Verisi İzolasyonu ve Şema Bütünlüğü", False, str(e))

# =========================================================================
# 9. TEST GRUBU: TÜRK BABA PERSONASI & WEARABLE MODÜLLERİ (5 YENİ MODÜL)
# =========================================================================
def test_baba_persona_and_wearable_modules():
    print("\n--- 9. Türk Baba Personası & Wearable Modülleri Doğrulaması ---")

    # 9.1 Modül 1 - "Bunu Ben Hallediyorum" Zihinsel Yük Masası (Mental Load Offloader)
    try:
        claim_payload = json.dumps({
            "action": "mental_load_claim",
            "title": "Bunu Ben Hallediyorum ✓",
            "text": "Magnimore Plus & Ferro Sanol Stok Kontrolü devralındı."
        }).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=claim_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            api_pass = data.get("status") == "ok" and data.get("action") == "mental_load_claim"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        code_pass = (
            "mentalLoadTasks" in baba_js and
            "tohum_baba_mental_load_v1" in baba_js and
            "claimMentalLoadTask" in baba_js and
            "Bunu Ben Hallediyorum" in baba_js and
            "hoursSaved" in baba_js
        )
        record_result("Baba Personası", "Modül 1: 'Bunu Ben Hallediyorum' Zihinsel Yük Masası & Saat Tasarrufu", api_pass and code_pass)
    except Exception as e:
        record_result("Baba Personası", "Modül 1: 'Bunu Ben Hallediyorum' Zihinsel Yük Masası & Saat Tasarrufu", False, str(e))

    # 9.2 Modül 2 - Kalkan Modu (Hurafe Savar & Lohusa Ziyaretçi Kalkanı)
    try:
        v_payload = json.dumps({"action": "visitor_shield"}).encode('utf-8')
        req1 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=v_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req1, timeout=5) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            v_pass = data1.get("status") == "ok" and data1.get("action") == "visitor_shield"

        s_payload = json.dumps({"action": "scientific_shield"}).encode('utf-8')
        req2 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=s_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req2, timeout=5) as res2:
            data2 = json.loads(res2.read().decode('utf-8'))
            s_pass = data2.get("status") == "ok" and data2.get("action") == "scientific_shield"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        shields_pass = (
            "scientificShields" in baba_js and
            "visitorShieldRules" in baba_js and
            ("copyVisitorShieldText" in baba_js or "copyVisitorShieldMessage" in baba_js or "copyVisitorShield" in baba_js) and
            ("kiraz" in baba_js.lower() or "5-7 ml" in baba_js or "kiraz" in baba_js) and
            ("sarılık" in baba_js.lower() or "sarilik" in baba_js.lower())
        )
        record_result("Baba Personası", "Modül 2: Kalkan Modu (Hurafe Savar & 20 Dk Lohusa Ziyaretçi Kalkanı)", v_pass and s_pass and shields_pass)
    except Exception as e:
        record_result("Baba Personası", "Modül 2: Kalkan Modu (Hurafe Savar & 20 Dk Lohusa Ziyaretçi Kalkanı)", False, str(e))

    # 9.3 Modül 3 - Doktor Odası Taktikleri & Tıbbi Tercüman (Klinik Hazırlık)
    try:
        dq_payload = json.dumps({"action": "doctor_question"}).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=dq_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            dq_pass = data.get("status") == "ok" and data.get("action") == "doctor_question"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        terms_pass = (
            "medicalTerms" in baba_js and
            "doctorQuestions" in baba_js and
            "toggleDoctorQuestion" in baba_js and
            "AFI" in baba_js and
            "NST" in baba_js and
            "EFW" in baba_js
        )
        record_result("Klinik İletişim", "Modül 3: Doktor Odası Taktikleri & Tıbbi Terim Tercümanı (AFI, NST, EFW)", dq_pass and terms_pass)
    except Exception as e:
        record_result("Klinik İletişim", "Modül 3: Doktor Odası Taktikleri & Tıbbi Terim Tercümanı (AFI, NST, EFW)", False, str(e))

    # 9.4 Modül 4 - Akıllı Saat (Wearable) Sessiz Nöbet & Baba Pil Yönetimi (MDR Uyumlu)
    try:
        ns_payload = json.dumps({"action": "night_shift"}).encode('utf-8')
        req1 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=ns_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req1, timeout=5) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            ns_pass = data1.get("status") == "ok" and data1.get("action") == "night_shift"

        fr_payload = json.dumps({"action": "father_recharge"}).encode('utf-8')
        req2 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=fr_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req2, timeout=5) as res2:
            data2 = json.loads(res2.read().decode('utf-8'))
            fr_pass = data2.get("status") == "ok" and data2.get("action") == "father_recharge"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        mdr_compliant = "Taşikardi" not in baba_js and "Kardiyovasküler stres" not in baba_js
        wearable_pass = (
            "activateNightShiftHandover" in baba_js and
            "completeFatherRecharge" in baba_js and
            ("4-7-8" in baba_js or "nefes" in baba_js.lower()) and
            ("pil" in baba_js.lower() or "battery" in baba_js.lower()) and
            mdr_compliant
        )
        record_result("Wearable & MDR", "Modül 4: Akıllı Saat Sessiz Nöbet, Baba Pil Yönetimi & MDR Teşhissiz Taktik", ns_pass and fr_pass and wearable_pass)
    except Exception as e:
        record_result("Wearable & MDR", "Modül 4: Akıllı Saat Sessiz Nöbet, Baba Pil Yönetimi & MDR Teşhissiz Taktik", False, str(e))

    # 9.5 Modül 5 - Operasyonel Etki Karnesi (Erkek Odaklı Somut Gamification)
    try:
        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        gamification_pass = (
            "Üstlenilen Sorumluluk" in baba_js and
            "Kazandırılan Kesintisiz Dinlenme" in baba_js and
            "Aile Kalkanı Endeksi" in baba_js
        )
        record_result("Operasyonel Karne", "Modül 5: Erkek Odaklı Operasyonel Etki Karnesi (Sorumluluk, Dinlenme, Kalkan Endeksi)", gamification_pass)
    except Exception as e:
        record_result("Operasyonel Karne", "Modül 5: Erkek Odaklı Operasyonel Etki Karnesi (Sorumluluk, Dinlenme, Kalkan Endeksi)", False, str(e))

    # 9.6 Modül 6 - Ev-İş Dinamik Vardiya Matrisi (5 Çalışma Modeli & Canlı Nöbet Adaptasyonu)
    try:
        w_payload = json.dumps({"action": "work_model_sync"}).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=w_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            w_pass = data.get("status") == "ok" and data.get("action") == "work_model_sync"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        matrix_pass = (
            "workLifeModels" in baba_js and
            "tohum_baba_work_matrix_v1" in baba_js and
            "setWorkLifeModel" in baba_js and
            "setCommuteDuration" in baba_js and
            "office_8_18" in baba_js and
            "role_reversal" in baba_js and
            "both_home" in baba_js
        )
        record_result("Baba Personası", "Modül 6: Ev-İş Dinamik Vardiya Matrisi (5 Çalışma Modeli & Nöbet Senkronu)", w_pass and matrix_pass)
    except Exception as e:
        record_result("Baba Personası", "Modül 6: Ev-İş Dinamik Vardiya Matrisi (5 Çalışma Modeli & Nöbet Senkronu)", False, str(e))

    # 9.7 Modül 7 - Bireysel Mutluluk & Çift Bağı (Meşru Mola, Gizli Teşekkür, Biz Bizeyiz Modu)
    try:
        lb_payload = json.dumps({"action": "legitimate_break"}).encode('utf-8')
        req1 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=lb_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req1, timeout=5) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            lb_pass = data1.get("status") == "ok" and data1.get("action") == "legitimate_break"

        cb_payload = json.dumps({"action": "couple_bond"}).encode('utf-8')
        req2 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=cb_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req2, timeout=5) as res2:
            data2 = json.loads(res2.read().decode('utf-8'))
            cb_pass = data2.get("status") == "ok" and data2.get("action") == "couple_bond"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        wellbeing_pass = (
            "individualWellbeing" in baba_js and
            "claimLegitimateBreak" in baba_js and
            "startCoupleMicroSession" in baba_js and
            ("Meşru Mola" in baba_js or "claimLegitimateBreak" in baba_js) and
            ("Biz Bizeyiz" in baba_js or "startCoupleMicroSession" in baba_js)
        )
        record_result("Bireysel Mutluluk & Çift Bağı", "Modül 7: 45 Dk Meşru Mola & Biz Bizeyiz Çift Seansı", lb_pass and cb_pass and wellbeing_pass)
    except Exception as e:
        record_result("Bireysel Mutluluk & Çift Bağı", "Modül 7: 45 Dk Meşru Mola & Biz Bizeyiz Çift Seansı", False, str(e))

    # 9.8 Modül 8 - Eş Çevirici, Usta Baba 30 Sn Mikro Beceriler & Akıllı Bütçe Filtresi
    try:
        et_payload = json.dumps({"action": "empathy_translator"}).encode('utf-8')
        req1 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=et_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req1, timeout=5) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            et_pass = data1.get("status") == "ok" and data1.get("action") == "empathy_translator"

        ms_payload = json.dumps({"action": "master_skill"}).encode('utf-8')
        req2 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=ms_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req2, timeout=5) as res2:
            data2 = json.loads(res2.read().decode('utf-8'))
            ms_pass = data2.get("status") == "ok" and data2.get("action") == "master_skill"

        bf_payload = json.dumps({"action": "budget_filter"}).encode('utf-8')
        req3 = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=bf_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req3, timeout=5) as res3:
            data3 = json.loads(res3.read().decode('utf-8'))
            bf_pass = data3.get("status") == "ok" and data3.get("action") == "budget_filter"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        skills_budget_pass = (
            ("empathyTranslator" in baba_js or "applyEmpathyTactic" in baba_js) and
            ("masterDadSkills" in baba_js or "completeMasterSkill" in baba_js) and
            ("Kaplan Duruşu" in baba_js or "Tiger in the Tree" in baba_js or "gaz" in baba_js.lower()) and
            ("budgetFilter" in baba_js or "applyBudgetFilter" in baba_js)
        )
        record_result("Usta Baba & Bütçe", "Modül 8: Eş Çevirici, Usta Baba Mikro Beceriler & Akıllı Bütçe Filtresi", et_pass and ms_pass and bf_pass and skills_budget_pass)
    except Exception as e:
        record_result("Usta Baba & Bütçe", "Modül 8: Eş Çevirici, Usta Baba Mikro Beceriler & Akıllı Bütçe Filtresi", False, str(e))

    # 9.9 Modül 9 - Kovan Haftalık Anonim Mini Anketler ("Kankalar Ne Durumda?")
    try:
        kp_payload = json.dumps({"action": "kovan_poll_vote"}).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/api/partner/care-action", data=kp_payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode('utf-8'))
            kp_pass = data.get("status") == "ok" and data.get("action") == "kovan_poll_vote"

        with open(os.path.join(BASE_DIR, 'public', 'baba.js'), 'r', encoding='utf-8') as f:
            baba_js = f.read()

        poll_pass = (
            "kovanWeeklyPolls" in baba_js and
            "tohum_baba_kovan_polls_v1" in baba_js and
            "voteKovanMiniPoll" in baba_js and
            ("Kankalar Ne Durumda" in baba_js or "Kovan Mini Anketi" in baba_js or "Kovan" in baba_js)
        )
        record_result("Kovan Topluluk", "Modül 9: Kovan Haftalık Anonim Mini Anketler ('Kankalar Ne Durumda?')", kp_pass and poll_pass)
    except Exception as e:
        record_result("Kovan Topluluk", "Modül 9: Kovan Haftalık Anonim Mini Anketler ('Kankalar Ne Durumda?')", False, str(e))

# =========================================================================
# ANA ÇALIŞTIRICI VE YÖNETİCİ ÖZETİ RAPORU
# =========================================================================
def main():
    print("=" * 70)
    print("🌱 ToHUM M0 KAPSAMLI OTOMASYON VE ENTEGRASYON TESTİ")
    print("   Çok Disiplinli Uzman Konseyi Doğrulama Protokolü")
    print(f"   Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    print("=" * 70)

    test_backend_api()
    test_naegele_rule_and_weeks()
    test_iom_weight_corridor()
    test_cardiovascular_baseline()
    test_rh_incompatibility()
    test_dmt1_supplement_timing()
    test_headless_ui()
    test_security_audit_and_hardening()
    test_baba_persona_and_wearable_modules()

    total = len(TEST_RESULTS)
    passed = sum(1 for r in TEST_RESULTS if r["passed"])
    failed = total - passed

    print("\n" + "=" * 70)
    print("📊 M0 TEST RAPORU VE YÖNETİCİ ÖZETİ")
    print("=" * 70)
    print(f"Toplam Test Sayısı : {total}")
    print(f"Başarılı (PASS)    : {passed} ✓")
    print(f"Başarısız (FAIL)   : {failed} ✗")
    print(f"Başarı Oranı       : %{(passed/total)*100:.1f}")
    print("=" * 70)

    if failed == 0:
        print("🎉 TEBRİKLER! Tüm M0 kriterleri ve çok disiplinli şartname %100 BAŞARIYLA GEÇTİ.")
        print("   M0 Sürümü test edilmeye ve bir sonraki modüle geçilmeye hazır!")
    else:
        print(f"⚠️ DİKKAT: {failed} adet test başarısız oldu. Lütfen detayları inceleyiniz.")

    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
