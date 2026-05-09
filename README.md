# Einstein Analyzer

Einstein Analyzer, metrik tensorden Christoffel sembolleri, Riemann/Ricci/Einstein tensorleri, skaler invariantlar, geodezik denklemleri ve temel T-duality ciktisi ureten PyQt5 tabanli bir masaustu uygulamasidir.

## Proje Yapisi

```text
.
├── src/
│   └── einstein_analyzer.py      # Ana uygulama
├── tests/
│   └── test_smoke.py             # Hizli duman testleri
├── archive/
│   ├── legacy/                   # Eski ana dosya
│   └── refactor_scripts/         # Gecmis tek seferlik duzenleme betikleri
├── dist/                         # Paketlenmis macOS .app ciktisi
├── christoffer_gui.py            # Eski komutlar icin uyumluluk baslaticisi
├── requirements.txt
└── EinsteinAnalyzer.spec         # PyInstaller paketleme ayari
```

## Kurulum

Python 3.13 ile test edildi.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

`venv` zorunlu degildir; sadece bagimliliklari projeden izole tutmak icin onerilir. Bilgisayarda PyQt5, SymPy, Matplotlib ve diger paketler zaten kuruluysa uygulama dogrudan calisir. Son kullanici icin en pratik secenek ise `dist/Einstein Analyzer.app` dosyasidir; bu paket Python ortami veya `venv` gerektirmez.

## Calistirma

```bash
python christoffer_gui.py
```

Alternatif:

```bash
python -m src.einstein_analyzer
```

## Test

GUI testleri ekransiz Qt modu ile calisir.

```bash
QT_QPA_PLATFORM=offscreen python tests/test_smoke.py
```

Test kapsami su temel akislari kontrol eder:

- LaTeX/render motorunun matrix ve display-math girdilerinde bos cikti uretmemesi
- Minkowski preset hesaplamasinin tamamlanmasi ve validation sonucunun gecmesi
- 2D T-duality duman testinin sonuc uretmesi

## Paketleme

macOS uygulama paketi icin:

```bash
./scripts/build_app.sh
```

Paket ciktisi `dist/Einstein Analyzer.app` altinda olusur.

## Notlar

- 7D ve ustu sembolik hesaplar dogal olarak agir olabilir. Uygulama bu durumda bazi pahali ciktilari otomatik kapatir.
- `archive/` altindaki dosyalar calisma gecmisi icindir; aktif uygulama kodu `src/einstein_analyzer.py` dosyasidir.
