# TensorForge Bitirme Projesi Stant, Poster ve Video Hazırlık Raporu

Hazırlanma tarihi: 16 Mayıs 2026  
İncelenen klasör: `/Users/emir/Desktop/bitirme projesi`  
Ana proje olarak değerlendirilen uygulama: `TensorForge`

## 1. Kısa Sonuç

Klasördeki aktif yazılım projesi `TensorForge` adlı Python/PyQt5 masaüstü uygulamasıdır. Proje, metrik tensör girdisinden Christoffel sembolleri, Riemann tensörü, Ricci tensörü, Ricci skaleri, Einstein tensörü, bazı skaler invariantlar, geodezik denklemler, T-duality/Buscher dönüşümü ve torsiyon çıktıları üretmektedir. Uygulama genel görelilik ve diferansiyel geometri hesaplarını sembolik olarak yapar; arka planda `SymPy`, arayüzde `PyQt5`, denklem görselleştirmede `Matplotlib`, paketlemede `PyInstaller` kullanır.

Stantta asıl mesaj şu olmalıdır:

> TensorForge, genel görelilikte kullanılan tensör hesaplarını manuel işlem yükünden kurtarıp kullanıcı dostu bir masaüstü arayüzünde sembolik olarak yapan bir analiz aracıdır. Kullanıcı koordinatları ve metrik tensörü girer; uygulama eğrilik, Einstein tensörü, geodezik denklemler ve bazı ileri geometri çıktıları üretir. Ayrıca T-duality ve torsiyon modülleriyle klasik eğrilik hesaplarının ötesine geçer.

## 2. Klasör İncelemesi

### 2.1. Ana Kod ve Uygulama Dosyaları

Aktif yazılım dosyaları:

- `src/einstein_analyzer.py`: Ana uygulama kodu. Arayüz, hesaplama thread'i, tensör hesapları, T-duality, torsiyon, validasyon ve çıktı yönetimi burada.
- `christoffer_gui.py`: Geriye dönük uyumluluk için başlatıcı dosya. Ana kodu `src.einstein_analyzer` içinden çağırıyor.
- `README.md`: Proje tanımı, kurulum, çalıştırma, test ve paketleme talimatları.
- `requirements.txt`: Kullanılan bağımlılıklar.
- `TensorForge.spec`: PyInstaller ile macOS uygulama paketi üretme ayarı.
- `scripts/build_app.sh`: Paketleme komutu.
- `tests/test_smoke.py`: Temel duman testleri.
- `tests/test_dimension_sweep.py`: 2D-11D arası temel hesap testleri, Buscher dönüşümü ve torsiyon testi.
- `dist/TensorForge.app`: Paketlenmiş macOS uygulaması.

### 2.2. Kullanılan Teknolojiler

- Python 3.13: Ana programlama dili.
- PyQt5 5.15.11: Masaüstü grafik arayüzü.
- SymPy 1.14.0: Sembolik matematik, türev, matris, sadeleştirme ve tensör ifadeleri.
- Matplotlib 3.10.8: LaTeX/mathtext sonuçlarını görsele dönüştürme.
- NumPy, SciPy: Bilimsel Python ekosistemi bağımlılıkları.
- Pillow: Görsel işleme bağımlılığı.
- PyInstaller: Uygulamayı son kullanıcı için `.app` paketine dönüştürme.

### 2.3. Proje Kapsamı

Bu rapor yalnızca `TensorForge` / `Einstein Analyzer` uygulamasını esas alır. Değerlendirilen proje; genel görelilik, diferansiyel geometri ve sembolik tensör hesaplama odaklı masaüstü yazılımıdır. Poster, video ve stant anlatımı bu kapsamın dışına çıkmamalıdır.

## 3. Projenin Akademik Özeti

### 3.1. Problem

Genel görelilik ve diferansiyel geometri konularında metrik tensörden eğrilik bileşenlerine ulaşmak çok adımlı ve hata yapmaya açık bir süreçtir. Christoffel sembolleri, Riemann tensörü, Ricci tensörü ve Einstein tensörü manuel olarak hesaplandığında özellikle yüksek boyutlarda işlem sayısı hızla artar. Öğrenciler ve araştırmacılar için bu hesapları tekrar tekrar elle yapmak zaman kaybına ve formül hatalarına neden olabilir.

### 3.2. Amaç

Projenin amacı, kullanıcıdan metrik tensör ve koordinat bilgisi alarak genel görelilikte kullanılan temel ve ileri tensör hesaplarını otomatikleştiren, görsel arayüzlü ve paketlenebilir bir masaüstü yazılımı geliştirmektir.

### 3.3. Hedef Kullanıcı

- Genel görelilik dersi alan öğrenciler.
- Diferansiyel geometri çalışan öğrenciler.
- Metrik tabanlı sembolik hesapları hızlıca kontrol etmek isteyen araştırmacılar.
- Teorik fizik, kozmoloji veya matematiksel fizik projelerinde prototip hesap yapmak isteyen kullanıcılar.

### 3.4. Projenin Katkısı

- Kullanıcı metrik tensörü elle girer, uygulama tensörleri otomatik hesaplar.
- Hazır metrik şablonlarıyla hızlı doğrulama yapılabilir.
- Ağır hesaplar seçilebilir çıktılarla kontrol altına alınır.
- T-duality ve torsiyon modülleri eklenerek kapsam klasik GR hesaplarının ötesine taşınır.
- Son kullanıcı için macOS `.app` paketi oluşturulmuştur.

## 4. Uygulama Nasıl Çalışıyor?

### 4.1. Ana Akış

1. Kullanıcı uzay-zaman boyutunu seçer.
2. Koordinatları girer. Örnek: `t, r, theta, phi`.
3. Metrik matris oluşturulur.
4. Kullanıcı metrik bileşenlerini SymPy/Python formatında girer.
5. İstenilen sonuç kategorileri seçilir.
6. Hesaplama başlatılır.
7. `HesaplamaThread` arka planda sembolik hesapları yapar.
8. Sonuçlar LaTeX/mathtext formatında görselleştirilir.
9. Uygulama validasyon ve hesaplama süresi bilgisini gösterir.

### 4.2. Arayüz Modülleri

Uygulamada üç ana modül vardır:

- `GR & Curvature`: Genel görelilik ve eğrilik hesapları.
- `T-Duality`: Metrik ve B-alanı üzerinden Buscher dönüşümü.
- `Torsion`: Özel afin bağlantı girdisiyle torsiyon hesabı.

### 4.3. Hazır Metrik Şablonları

Kodda şu presetler bulunuyor:

- 4D Minkowski: Düz uzay-zaman. Metrik diyagonal olarak `[-1, 1, 1, 1]`.
- 4D Schwarzschild: Küresel simetrik kara delik metriği.
- 4D de Sitter: Kozmolojik genişleme örneği.
- 5D Tangherlini black hole: Schwarzschild çözümünün 5 boyutlu genellemesi.
- 11D de Sitter: Yüksek boyutlu kozmolojik metrik.
- Özel metrik: Kullanıcının kendi metrik bileşenlerini girdiği mod.

### 4.4. Giriş Formatı

Uygulama SymPy söz dizimini kullanır:

- Üs alma için `**` kullanılır, `^` kullanılmaz.
- Çarpma için `*` kullanılır, örtük çarpım kullanılmaz.
- Doğru örnek: `r**2`, `sin(theta)**2`, `exp(2*H*t)`.
- Yanlış örnek: `r^2`, `2Ht`, `e^(2Ht)`, `sin²(theta)`.

Bu formatı stantta özellikle bilmek gerekir. Çünkü jüri "neden `^` değil de `**`?" diye sorabilir. Cevap: Python ve SymPy'de üs alma operatörü `**` olduğu için bu format kullanılmıştır; `^` Python'da bit düzeyinde XOR anlamına gelir.

## 5. Matematiksel Temel

### 5.1. Metrik Tensör

Metrik tensör `g_ij`, uzay-zamanın geometrisini belirler. Uzaklık, zaman aralığı ve eğrilik hesaplarının başlangıç noktasıdır. TensorForge kullanıcıdan bu matrisi alır.

Stant cevabı:

> Metrik tensör, uzay-zamanın geometrisini tanımlayan temel girdidir. Uygulamadaki tüm eğrilik hesapları bu metrikten türetilir.

### 5.2. Ters Metrik

Hesaplamalarda `g^ij` ters metriği gerekir. Kodda `metric_matrix.inv()` ile alınır. Eğer determinant sıfırsa metrik terslenemez ve uygulama hata verir.

Stant cevabı:

> Ters metrik, indis yükseltme ve Christoffel sembollerinin hesaplanması için gereklidir. Determinant sıfırsa metrik dejeneredir ve eğrilik hesapları sağlıklı yapılamaz.

### 5.3. Christoffel Sembolleri

Christoffel sembolleri bağlantı katsayılarıdır. Levi-Civita bağlantısı için formül:

```text
Gamma^k_ij = 1/2 * g^km * (d_i g_jm + d_j g_im - d_m g_ij)
```

Kodda her `k, i, j` için sembolik türev alınır ve sonuç sadeleştirilir. Simetriden dolayı `Gamma^k_ij = Gamma^k_ji` kabul edilir.

Stant cevabı:

> Christoffel sembolleri, metrikten türetilen bağlantı katsayılarıdır. Eğrilik ve geodezik denklemlerinin ara adımıdır.

### 5.4. Riemann Tensörü

Riemann tensörü uzayın gerçek eğriliğini ölçer. Düz uzayda tüm bileşenleri sıfır olur.

Stant cevabı:

> Riemann tensörü, uzay-zamanın eğriliğini en genel şekilde ifade eder. Minkowski metriğinde sıfır çıkması uygulamanın temel doğrulamalarından biridir.

### 5.5. Ricci Tensörü ve Ricci Skaleri

Ricci tensörü Riemann tensörünün kontraksiyonudur. Ricci skaleri ise Ricci tensörünün metrik ile tekrar kontrakte edilmesidir.

Stant cevabı:

> Ricci tensörü ve Ricci skaleri, Einstein alan denklemlerinde kullanılan eğrilik özetleridir. Riemann tensöründeki bilgiyi daha kompakt hale getirirler.

### 5.6. Einstein Tensörü

Einstein tensörü:

```text
G_ij = R_ij - 1/2 * R * g_ij
```

Genel görelilikte enerji-momentum tensörüyle ilişkilidir. Vakum çözümlerinde genellikle sıfır beklenir.

Stant cevabı:

> Einstein tensörü, uzay-zaman eğriliğini madde-enerji dağılımıyla ilişkilendiren temel tensördür. Uygulama Ricci tensörü ve Ricci skalerinden bunu otomatik üretir.

### 5.7. Geodezik Denklemler

Geodezik denklem serbest parçacığın eğri uzay-zamandaki doğal yolunu verir:

```text
d²x^k/dtau² + Gamma^k_ij * dx^i/dtau * dx^j/dtau = 0
```

Stant cevabı:

> Geodezik denklem, eğri uzay-zamanda serbest hareketin yolunu tanımlar. Uygulama Christoffel sembollerini kullanarak her koordinat için diferansiyel denklem üretir.

### 5.8. Kretschmann Skaleri

Kretschmann skaleri `K = R_abcd R^abcd` biçimindedir. Tekil noktaların analizinde kullanılabilir.

Stant cevabı:

> Kretschmann skaleri eğriliğin koordinattan bağımsız skaler ölçülerinden biridir. Kara delik metriklerinde tekillik analizi için değerlidir.

### 5.9. Weyl Tensörü ve Schouten Tensörü

Weyl tensörü konformal eğriliği ifade eder ve kodda `n >= 4` için hesaplanır. Schouten tensörü Weyl hesabında ara bileşen olarak kullanılır.

Stant cevabı:

> Weyl tensörü, uzay-zamanın konformal eğrilik kısmını ayırır. Dört ve daha yüksek boyutlarda anlamlıdır.

### 5.10. T-Duality ve Buscher Dönüşümü

T-duality modülü, metrik `g_ij` ve antisimetik B-alanı `B_ij` üzerinden seçilen izometri yönünde Buscher dönüşümü uygular. Kodda `buscher_transform` fonksiyonu ile `g'_ij` ve `B'_ij` hesaplanır.

Stant cevabı:

> T-duality, özellikle sicim teorisinde kullanılan bir dualite dönüşümüdür. Uygulamada kullanıcı metrik, B-alanı ve izometri yönünü seçer; Buscher formülleriyle dual metrik ve dual B-alanı üretilir.

### 5.11. Torsiyon

Torsiyon, bağlantının alt indislerde simetrik olmamasından doğar:

```text
T^k_ij = Gamma^k_ij - Gamma^k_ji
```

Kodda kullanıcı özel bağlantı bileşenleri girebilir. Örneğin:

```text
Gamma^0_12 = r
Gamma^0_21 = -r
```

Stant cevabı:

> Levi-Civita bağlantısı torsiyonsuzdur. Ancak özel afin bağlantı girilirse bağlantının antisimetik kısmından torsiyon tensörü hesaplanabilir.

## 6. Yazılım Mimarisi

### 6.1. Ana Sınıflar

- `AnaPencere`: PyQt5 ana penceresi. UI bileşenleri, modül geçişleri, metrik girişi, sonuç alanları ve kullanıcı etkileşimi burada yönetilir.
- `HesaplamaThread`: Ağır sembolik hesapları arayüzü dondurmadan arka planda yapar.
- `HoverButton`: Arayüzde özel buton davranışı.
- `CardWidget`: Kart benzeri UI bileşeni.

### 6.2. Neden QThread Kullanılmış?

Sembolik tensör hesapları yüksek boyutlarda uzun sürebilir. Bu işlemler ana UI thread'inde yapılsaydı arayüz donardı. `QThread` sayesinde hesaplama arka planda yapılır, ilerleme bilgisi sinyallerle arayüze aktarılır.

Stant cevabı:

> PyQt arayüzünün donmaması için hesaplama kısmını `QThread` içine aldım. Böylece kullanıcı ilerleme çubuğunu görebiliyor ve uygulama yanıt vermeye devam ediyor.

### 6.3. Seçimli Hesaplama

Kodda her çıktı için `selected_keys` mantığı vardır. Kullanıcı hangi sonuçları seçerse sadece gerekli hesaplar yapılır. Örneğin sadece Ricci skaleri isteniyorsa gereksiz ağır invariantlar hesaplanmaz.

Stant cevabı:

> Tüm tensörleri her zaman hesaplamak performansı düşürür. Bu yüzden seçili çıktılara göre minimum gerekli hesap zincirini çalıştırıyorum.

### 6.4. Yüksek Boyut Performans Önlemi

Kodda boyut 7'den büyük olduğunda bazı ağır çıktılar otomatik kapatılır:

- Alt indisli Riemann
- Weyl
- Kretschmann
- Pontryagin
- Genel invariantlar

Stant cevabı:

> Tensör bileşen sayısı boyut arttıkça çok hızlı büyüyor. Bu yüzden yüksek boyutta pahalı hesapları otomatik kapatıp kullanıcı isterse manuel seçmesine izin veriyorum.

### 6.5. Önbellekleme

Kodda son metrik, B-alanı, koordinatlar, izometri yönü, modül ve seçilen çıktılardan bir hash oluşturuluyor. Aynı durum tekrar hesaplanırsa sonuç önbellekten yükleniyor.

Stant cevabı:

> Aynı girdilerle tekrar hesaplama yapılırsa uygulama gereksiz sembolik işlem yapmıyor, önceki sonucu önbellekten gösteriyor.

### 6.6. Hata Yönetimi

Uygulama şu hataları yakalıyor:

- Koordinat sayısı ile boyut uyuşmazlığı.
- Metrik matrisi oluşturulmamış olması.
- SymPy formatı hatalı metrik girdisi.
- Tersi alınamayan metrik.
- B-alanı giriş hatası.
- İzometri yönünde `g_kk = 0` olması.

Stant cevabı:

> Kullanıcı hatalarını erken yakalayacak doğrulamalar ekledim. Böylece sembolik hesap başlamadan önce anlaşılır hata mesajı veriliyor.

## 7. Test ve Doğrulama

### 7.1. Test Dosyaları

Projede iki ana test dosyası var:

- `tests/test_smoke.py`
- `tests/test_dimension_sweep.py`

### 7.2. Duman Testleri

`test_smoke.py` şunları kontrol eder:

- LaTeX/render motoru matris ve display-math girdilerinde boş sonuç üretmiyor.
- Minkowski preset'i hesaplanıyor ve validasyon geçiyor.
- 2D T-duality örneği sonuç üretiyor.
- Hazır uzay-zaman presetleri beklenen koordinat ve metrikleri veriyor.

### 7.3. Boyut Testleri

`test_dimension_sweep.py` şunları kontrol eder:

- 2D'den 11D'ye kadar güvenli çıktıların çalışması.
- Hafif 2D metrikte tüm sonuç kategorilerinin üretilebilmesi.
- Torsion modunda özel afin bağlantıdan torsiyon hesaplanması.
- 2D ve 3D Buscher dönüşümlerinin sembolik beklenen sonuçlarla uyuşması.

### 7.4. Validasyon Mantığı

Kodda bazı metrikler için otomatik doğrulama vardır:

- Minkowski: Riemann bileşenleri sıfır olmalı.
- Schwarzschild/Tangherlini: Ricci ve Ricci skaleri vakum için sıfır beklenir.
- de Sitter: Ricci skaleri `D(D-1)H^2` beklenir.
- Özel metrik: Doğrulama atlanır.

Stant cevabı:

> Validasyon için bilinen analitik çözümleri kullandım. Minkowski düz uzay olduğu için eğrilik sıfır çıkmalı; Schwarzschild vakum çözümü olduğu için Ricci sıfır olmalı; de Sitter için beklenen Ricci skaleri formülü kontrol ediliyor.

## 8. Stantta Mutlaka Bilmen Gerekenler

### 8.1. 30 Saniyelik Açıklama

> Projem TensorForge, genel görelilikteki tensör hesaplarını otomatik yapan PyQt5 tabanlı bir masaüstü uygulamasıdır. Kullanıcı koordinatları ve metrik tensörü giriyor; uygulama Christoffel sembolleri, Riemann, Ricci, Einstein tensörü, geodezik denklemler ve skaler invariantları sembolik olarak hesaplıyor. Ayrıca T-duality ve torsiyon modülleri var. Amacım, elle yapılması uzun ve hata riski yüksek matematiksel işlemleri kullanıcı dostu bir arayüzle hızlı ve doğrulanabilir hale getirmekti.

### 8.2. 1 Dakikalık Açıklama

> TensorForge, diferansiyel geometri ve genel görelilik hesapları için geliştirdiğim bir analiz aracıdır. Uygulamanın girdisi metrik tensör ve koordinatlardır. Bu girdilerden önce ters metrik, sonra Christoffel sembolleri, ardından Riemann, Ricci, Ricci skaleri ve Einstein tensörü hesaplanır. Kullanıcı isterse geodezik denklemleri, Kretschmann skaleri, Weyl tensörü ve diğer invariantları da alabilir. Hesaplamalar SymPy ile sembolik olarak yapılır. PyQt5 arayüzü sayesinde kullanıcı metrikleri matris olarak girebilir, hazır metrikleri seçebilir ve sonuçları görsel denklem formatında inceleyebilir. Ağır hesaplar arayüzü dondurmasın diye QThread kullanıldı. Testlerde Minkowski, Schwarzschild, de Sitter, T-duality ve 2D-11D boyut akışları kontrol edildi.

### 8.3. 3 Dakikalık Demo Akışı

1. Uygulamayı aç.
2. `4D Minkowski` presetini seç.
3. Christoffel, Riemann, Ricci, Ricci Scalar, Einstein çıktılarını seç.
4. Hesapla.
5. "Minkowski düz uzay olduğu için tüm eğrilik bileşenleri sıfır beklenir" diye anlat.
6. `4D Schwarzschild` presetini seç.
7. Ricci ve Einstein çıktısını göster.
8. "Schwarzschild vakum çözümü olduğu için Ricci tarafında sıfır beklenir" diye anlat.
9. T-Duality moduna geç.
10. 2D basit örnekle B-alanı ve izometri yönünü göster.
11. "Bu mod Buscher dönüşümüyle dual metrik ve B-alanı çıkarıyor" diye bitir.

### 8.4. Jüriye Gösterilecek En Güçlü Noktalar

- Hazır metriklerle hızlı demo yapılabiliyor.
- Sembolik sonuç üretimi var.
- Ağır işlemler arka planda çalışıyor.
- Seçimli hesaplama ile performans kontrol ediliyor.
- Test dosyaları mevcut.
- Paketlenmiş `.app` çıktısı var.
- GR dışında T-duality ve torsiyon gibi ileri modüller de var.

## 9. Olası Stant Soruları ve Hazır Cevaplar

### Soru 1: Projen tam olarak ne yapıyor?

Cevap:

> Metrik tensörden genel görelilikte kullanılan temel tensörleri hesaplıyor. Christoffel sembolleri, Riemann, Ricci, Ricci skaleri, Einstein tensörü, geodezik denklemler ve bazı skaler invariantları sembolik olarak üretiyor.

### Soru 2: Neden böyle bir projeye ihtiyaç var?

Cevap:

> Bu hesaplar elle yapıldığında uzun, tekrar eden ve hata yapmaya açık işlemlerden oluşuyor. Özellikle boyut arttığında bileşen sayısı çok büyüyor. Proje bu süreci otomatikleştirip öğrenci ve araştırmacı için hızlı kontrol aracı sunuyor.

### Soru 3: Projenin girdisi nedir?

Cevap:

> Boyut, koordinatlar ve metrik tensör bileşenleri. T-duality modunda ek olarak antisimetik B-alanı ve izometri yönü giriliyor. Torsiyon modunda ise özel afin bağlantı bileşenleri girilebiliyor.

### Soru 4: Çıktı nedir?

Cevap:

> Seçilen kategoriye göre tensör bileşenleri, skaler invariantlar, geodezik denklemler, dual metrik/B-alanı veya torsiyon bileşenleri.

### Soru 5: Hesaplamaları hangi kütüphane yapıyor?

Cevap:

> Sembolik matematik için SymPy kullanıyorum. Matris işlemleri, türev alma, sadeleştirme ve sembolik ifadeler SymPy üzerinden yapılıyor.

### Soru 6: Arayüz için neden PyQt5 seçtin?

Cevap:

> Masaüstü uygulaması geliştirmek için olgun ve güçlü bir framework. Matris girişi, sekmeli sonuç alanları, progress bar ve arka plan thread yapısı için uygun.

### Soru 7: Hesaplama sırasında arayüz neden donmuyor?

Cevap:

> Çünkü ağır sembolik hesapları `QThread` içinde çalıştırıyorum. Ana arayüz thread'i kullanıcı etkileşimine açık kalıyor.

### Soru 8: Minkowski metriğinde ne beklenir?

Cevap:

> Minkowski düz uzay-zaman olduğu için Christoffel, Riemann, Ricci ve Einstein tensörlerinin sıfır çıkması beklenir.

### Soru 9: Schwarzschild metriğinde ne kontrol ediyorsun?

Cevap:

> Schwarzschild metriği vakum çözümüdür. Bu yüzden Ricci tensörü ve Ricci skaleri sıfır beklenir.

### Soru 10: de Sitter için validasyon nasıl?

Cevap:

> D boyutlu de Sitter uzayında Ricci skaleri `D(D-1)H^2` beklenir. Kod bu formülle karşılaştırma yapıyor.

### Soru 11: T-duality nedir?

Cevap:

> Sicim teorisinde kullanılan bir dualite dönüşümüdür. Belirli bir izometri yönünde metrik ve B-alanı Buscher formülleriyle başka bir eşdeğer geometriye dönüştürülür.

### Soru 12: B-alanı neden antisimetik?

Cevap:

> B-alanı iki-form olarak düşünüldüğü için antisimetiktir. Bu yüzden `B_ij = -B_ji` koşulu uygulanır.

### Soru 13: Torsiyon ne demektir?

Cevap:

> Torsiyon, bağlantının alt indislerde simetrik olmamasından kaynaklanır. Formülü `T^k_ij = Gamma^k_ij - Gamma^k_ji` şeklindedir.

### Soru 14: Levi-Civita bağlantısında torsiyon var mı?

Cevap:

> Hayır. Levi-Civita bağlantısı metrik uyumlu ve torsiyonsuz kabul edilir. Uygulamada torsiyon için kullanıcı özel bağlantı girebilir.

### Soru 15: Boyut artınca neden yavaşlıyor?

Cevap:

> Tensör bileşen sayısı boyutun kuvvetleriyle artıyor. Riemann tensörü dört indisli olduğu için boyut büyüdükçe hesaplama maliyeti çok hızlı yükseliyor.

### Soru 16: Performans için ne yaptın?

Cevap:

> Seçimli hesaplama yaptım, yüksek boyutta ağır invariantları otomatik kapattım, arka plan thread kullandım, sıfır bileşenleri gizleme seçeneği ekledim ve aynı girdiler için önbellekleme kullandım.

### Soru 17: Projenin testleri var mı?

Cevap:

> Evet. Smoke testler, preset tutarlılık testleri, 2D-11D boyut testleri, T-duality sembolik beklenen sonuç testleri ve torsiyon testi var.

### Soru 18: Kullanıcı yanlış ifade girerse ne olur?

Cevap:

> SymPy parse hatası yakalanır ve kullanıcıya hangi metrik veya B-alanı hücresinde hata olduğu gösterilir.

### Soru 19: Projenin sınırlılıkları nelerdir?

Cevap:

> Çok yüksek boyutlu ve karmaşık sembolik metriklerde hesaplama süresi artabilir. Ayrıca uygulama sayısal simülasyon değil, sembolik analiz aracıdır. Karmaşık ifadelerde sadeleştirme de SymPy'nin kapasitesine bağlıdır.

### Soru 20: Projeyi nasıl geliştirebilirsin?

Cevap:

> Daha gelişmiş sadeleştirme seçenekleri, PDF/LaTeX rapor çıktısı, web arayüzü, daha fazla hazır metrik, sayısal geodezik çizimi, 3D görselleştirme ve daha kapsamlı test setleri eklenebilir.

### Soru 21: Neden masaüstü uygulaması yaptın, web değil?

Cevap:

> Bu tür sembolik hesaplar yerel ortamda daha kontrollü çalışıyor. Masaüstü uygulaması sayesinde paketlenmiş `.app` ile internet bağımlılığı olmadan çalışabiliyor.

### Soru 22: Sonuçları nasıl görselleştiriyorsun?

Cevap:

> Sonuçları LaTeX benzeri metin olarak oluşturup Matplotlib ile şeffaf arka planlı görsellere dönüştürüyorum. Böylece arayüzde denklemler daha okunabilir oluyor.

### Soru 23: Projede en zorlandığın kısım neydi?

Cevap:

> Hem sembolik hesapların doğruluğunu korumak hem de arayüz performansını yönetmek zordu. Özellikle yüksek boyutlarda işlem sayısı arttığı için hangi çıktının ne zaman hesaplanacağını iyi kontrol etmek gerekti.

### Soru 24: Bu proje hangi ders/alan bilgilerini kullanıyor?

Cevap:

> Python programlama, masaüstü arayüz geliştirme, sembolik matematik, lineer cebir, diferansiyel geometri, genel görelilik ve yazılım testleri.

### Soru 25: Danışman veya jüri "özgünlük nedir?" derse

Cevap:

> Hazır CAS araçları tensör hesabı yapabilse de bu proje belirli bir akademik kullanım senaryosu için sadeleştirilmiş, görsel arayüzlü, hazır metrikli, seçilebilir çıktılı, T-duality ve torsiyon modülleri olan bir eğitim/analiz aracıdır. Özgün katkım bu iş akışını tek masaüstü uygulamasında birleştirmemdir.

## 10. Poster Yönergesine Göre Yapılacaklar

İncelenen rehber: `/Users/emir/Desktop/YMH432-Poster_Video_Yonergesi-2026-4.pdf`

### 10.1. Zorunlu Poster Kuralları

Yönergeye göre poster:

- Dikey oryantasyonda olmalı.
- 70x100 cm boyutunda hazırlanmalı.
- Renkli çıktı alınmalı.
- Times New Roman fontu tercih edilmeli.
- Ankara Üniversitesi 80. Yıl logosu sol üst köşede olmalı.
- Mühendislik Fakültesi logosu sağ üst köşede olmalı.
- Projenin tam başlığı bulunmalı.
- Bölüm adı `Yazılım Mühendisliği` bulunmalı.
- Danışman öğretim üyesinin unvanı, adı ve soyadı yazılmalı.
- Öğrencilerin adları, soyadları ve öğrenci numaraları bulunmalı.
- Proje videosunun QR kodu sağ alt köşede bulunmalı.
- Varsa GitHub veya proje web sayfası linkleri eklenebilir.
- Poster dosyası `Proje No.pdf` formatında adlandırılmalı.

### 10.2. Font Boyutları

Yönergedeki önerilen punto aralıkları:

- Proje başlığı: 56-64 punto, kalın, ortalanmış.
- Alt başlıklar: 36-48 punto, kalın.
- Gövde metni: 24-32 punto.
- Satır aralığı: 1.15-1.5.

### 10.3. Poster İçerik Önerisi

TensorForge posteri için önerilen bölümler:

1. Başlık ve kimlik bilgileri
2. Problem
3. Amaç
4. Yöntem / Mimari
5. Uygulama Modülleri
6. Örnek Sonuçlar
7. Test ve Doğrulama
8. Sonuç ve Katkılar
9. QR kod ve bağlantılar

### 10.4. Postere Yazılacak Başlık

Önerilen başlık:

```text
TensorForge: Genel Görelilik için Sembolik Tensör ve Eğrilik Analiz Aracı
```

Alternatif daha kısa başlık:

```text
TensorForge: Metrik Tabanlı Eğrilik Analiz Uygulaması
```

### 10.5. Poster Özet Metni

Posterde kullanılabilecek kısa özet:

> TensorForge, metrik tensör girdisinden genel görelilikte kullanılan Christoffel sembolleri, Riemann tensörü, Ricci tensörü, Ricci skaleri, Einstein tensörü, geodezik denklemler ve bazı skaler invariantları sembolik olarak hesaplayan PyQt5 tabanlı bir masaüstü uygulamasıdır. Uygulama, kullanıcı dostu arayüzü ve hazır metrik şablonlarıyla karmaşık tensör hesaplarını hızlı, okunabilir ve doğrulanabilir hale getirmeyi amaçlar. Ek olarak T-duality ve torsiyon modülleri ile ileri geometri hesaplarına destek sağlar.

### 10.6. Poster Problem Metni

> Genel görelilikte metrik tensörden eğrilik bileşenlerine ulaşmak çok adımlı ve hata yapmaya açık bir süreçtir. Boyut arttıkça tensör bileşen sayısı hızla büyür ve manuel hesaplama pratik olmaktan çıkar. Bu durum, öğrenme ve doğrulama süreçlerinde yazılım destekli sembolik hesaplama ihtiyacını ortaya çıkarır.

### 10.7. Poster Amaç Metni

> Bu çalışmanın amacı, kullanıcıdan alınan koordinat ve metrik tensör bilgileriyle temel ve ileri eğrilik hesaplarını otomatik olarak yapan, sonuçları okunabilir matematiksel formatta sunan ve son kullanıcıya paketlenebilir bir masaüstü uygulaması geliştirmektir.

### 10.8. Poster Yöntem/Mimari Metni

> Uygulama Python diliyle geliştirilmiştir. Grafik arayüz PyQt5 ile oluşturulmuş, sembolik matematik işlemleri SymPy ile gerçekleştirilmiştir. Ağır hesaplamaların arayüzü dondurmaması için QThread kullanılmıştır. Sonuçlar LaTeX/mathtext formatında hazırlanarak Matplotlib yardımıyla görsel çıktıya dönüştürülmüştür. Paketleme süreci PyInstaller ile yapılmıştır.

### 10.9. Poster Modül Metni

Posterde üç modül kısa kutular halinde verilebilir:

- GR & Curvature: Christoffel, Riemann, Ricci, Einstein, geodezik ve invariant hesapları.
- T-Duality: B-alanı ve izometri yönüyle Buscher dönüşümü.
- Torsion: Özel afin bağlantıdan torsiyon tensörü ve torsiyon skalerleri.

### 10.10. Poster Test/Doğrulama Metni

> Doğrulama sürecinde bilinen metrikler kullanılmıştır. Minkowski metriğinde eğrilik bileşenlerinin sıfır olması, Schwarzschild metriğinde Ricci bileşenlerinin vakum çözümüyle uyumlu olması ve de Sitter metriğinde beklenen Ricci skalerinin elde edilmesi kontrol edilmiştir. Ayrıca 2D-11D arası boyut testleri, T-duality sembolik sonuç testleri ve torsiyon modu testleri uygulanmıştır.

### 10.11. Poster Sonuç Metni

> TensorForge, genel görelilik hesaplarının görsel ve etkileşimli bir masaüstü ortamında yapılmasını sağlayan bir analiz aracıdır. Proje; sembolik hesaplama, kullanıcı arayüzü, performans yönetimi, validasyon ve paketleme bileşenlerini bir araya getirerek eğitim ve araştırma amaçlı kullanılabilecek bir yazılım prototipi ortaya koymuştur.

### 10.12. Poster Görsel Yerleşim Önerisi

70x100 cm dikey poster için önerilen yerleşim:

- Üst bant: Sol logo, ortada başlık, sağ logo.
- Başlık altı: Öğrenci, danışman, bölüm bilgileri.
- Sol sütun: Problem, amaç, hedef kullanıcı.
- Orta sütun: Mimari akış diyagramı ve uygulama ekran görüntüsü.
- Sağ sütun: Modüller, örnek sonuçlar, test/validasyon.
- Alt bant: Sonuç, katkılar, QR kod, GitHub/video bağlantısı.

### 10.13. Posterde Kullanılabilecek Diyagram

Basit akış:

```text
Koordinatlar + Metrik Tensör
        |
        v
SymPy Sembolik Hesap Motoru
        |
        v
Christoffel -> Riemann -> Ricci -> Einstein
        |
        v
Geodezik, Invariantlar, T-Duality, Torsiyon
        |
        v
PyQt5 Arayüzünde Matematiksel Sonuçlar
```

### 10.14. Poster İçin Kritik Uyarılar

- Çok uzun paragraf yazma. Madde ve diyagram ağırlıklı kullan.
- Ekran görüntüsü mutlaka ekle.
- Kod ekranı yerine kullanıcı arayüzü ve sonuç ekranı göster.
- QR kodu gerçekten çalışıyor mu kontrol et.
- Poster çıktısını 70x100 cm almadan önce PDF ölçüsünü kontrol et.
- Dosya adını yönergeye göre `Proje No.pdf` yap.
- Danışman onayı almadan teslim etme.

## 11. Video Yönergesine Göre Yapılacaklar

### 11.1. Zorunlu Video Kuralları

Yönergeye göre video:

- Yatay 16:9 oryantasyonda olmalı.
- Dikey video değerlendirmeye alınmayacak.
- Minimum 1080p Full HD olmalı.
- Süre en az 30 saniye, en fazla 75 saniye olmalı.
- Tanıtım/reklam filmi niteliğinde olmalı.
- Uygun ses veya müzik ile desteklenmeli.
- Anlatım varsa akademik üslup ve anlaşılır diksiyon kullanılmalı.
- Ses kaydı yankı, arka plan gürültüsü ve dış seslerden izole edilmeli.
- Video dosyası `Proje No.mp4` formatında adlandırılmalı.
- Teslimden önce danışman onayı alınmalı.

### 11.2. Önerilen Video Süresi

En ideal süre: 60-70 saniye.

30 saniye çok kısa kalabilir. 75 saniyeyi aşmak yönergeye aykırı olur. Bu yüzden hedef süre 65 saniye olmalıdır.

### 11.3. Video Akış Planı

Önerilen 65 saniyelik akış:

- 0-5 sn: Başlık ekranı, TensorForge logosu/isim, proje başlığı.
- 5-12 sn: Problem tanımı.
- 12-22 sn: Uygulama arayüzü ve metrik girişi.
- 22-35 sn: Christoffel, Ricci, Einstein sonuçlarının gösterimi.
- 35-45 sn: Hazır metrik validasyonu.
- 45-55 sn: T-duality ve torsiyon modülleri kısa gösterimi.
- 55-65 sn: Katkılar, danışman/öğrenci bilgisi, QR veya GitHub bağlantısı.

### 11.4. Video Seslendirme Metni

Yaklaşık 60-70 saniyelik metin:

> TensorForge, genel görelilik ve diferansiyel geometri hesapları için geliştirilmiş PyQt5 tabanlı bir masaüstü uygulamasıdır. Genel görelilikte metrik tensörden Christoffel sembolleri, Riemann, Ricci ve Einstein tensörlerine ulaşmak çok adımlı ve hata yapmaya açık bir süreçtir. TensorForge bu işlemleri kullanıcı dostu bir arayüzde otomatikleştirir.
>
> Kullanıcı koordinatları ve metrik tensör bileşenlerini girer veya hazır metrik şablonlarından birini seçer. Uygulama hesaplamaları SymPy ile sembolik olarak yapar ve sonuçları okunabilir matematiksel formatta gösterir. Minkowski, Schwarzschild ve de Sitter gibi bilinen metriklerle doğrulama yapılabilir.
>
> Proje ayrıca geodezik denklemler, skaler invariantlar, T-duality için Buscher dönüşümü ve özel afin bağlantıdan torsiyon hesabı gibi ileri özellikler içerir. Ağır hesaplamalar arayüzü dondurmamak için arka planda çalıştırılır. TensorForge, öğrenciler ve araştırmacılar için karmaşık tensör hesaplarını hızlı, görsel ve doğrulanabilir hale getiren bir analiz aracıdır.

### 11.5. Video İçin Ekran Kaydı Planı

Kayıt sırasında yapılacaklar:

1. Uygulamayı aç.
2. Başlık ve arayüz net görünsün.
3. `4D Minkowski` presetini seç.
4. Metrik matrisin dolduğunu göster.
5. Christoffel/Riemann/Ricci/Einstein seçimlerini göster.
6. Hesapla butonuna bas.
7. Validasyon geçti mesajını göster.
8. `4D Schwarzschild` presetine geç.
9. Ricci veya Einstein sonucunu kısa göster.
10. T-Duality sekmesine geç.
11. B-alanı ve izometri yönü alanını göster.
12. Son ekranda proje adı, öğrenci, danışman, bölüm bilgisi göster.

### 11.6. Video Teknik Ayarları

- Çözünürlük: 1920x1080.
- Oran: 16:9.
- Format: `.mp4`.
- FPS: 30 fps yeterli, 60 fps de olabilir.
- Ses: Gürültüsüz, yankısız.
- Müzik: Sesi bastırmayan düşük seviyeli arka plan.
- Yazılar: Büyük ve kısa olmalı.
- Ekran kaydı: Arayüz yakınlaştırılmış ve okunabilir olmalı.

### 11.7. Video İçin Yapılmaması Gerekenler

- Dikey video çekme.
- 75 saniyeyi geçme.
- Kod dosyasında uzun uzun gezinme.
- Küçük yazılı terminal ekranı gösterme.
- Arka plan gürültülü ses kullanma.
- Sadece slayt gösterisi yapma.
- Projenin amacını söylemeden doğrudan teknik detaya girme.

## 12. Teslim ve Danışman Onayı

Yönergeye göre:

- Poster dosyası: `Proje No.pdf`
- Video dosyası: `Proje No.mp4`
- Poster ve video danışman onayından geçmeli.
- Son teslim tarihine kadar e-Kampüs'e yüklenmeli.
- Sunum günü 70x100 cm renkli poster çıktısı getirilmelidir.
- Teslim edilen poster ve videolar bölüm web sayfası ve YouTube kanalında paylaşılabilir.

Yapılacak kontrol listesi:

- Proje numaranı kesinleştir.
- Poster dosya adını doğru yaz.
- Video dosya adını doğru yaz.
- QR kodu test et.
- Poster PDF ölçüsünü 70x100 cm kontrol et.
- Video süresini 30-75 saniye aralığında kontrol et.
- Video çözünürlüğünü 1080p kontrol et.
- Danışmana gönder ve onay al.
- e-Kampüs yüklemesini son tarihten önce yap.
- Poster çıktısını sunumdan önce al.

## 13. Stantta Çalışman Gereken Teknik Konular

### 13.1. Mutlaka Öğren

- Metrik tensör nedir?
- Christoffel sembolleri ne işe yarar?
- Riemann, Ricci ve Einstein tensörleri arasındaki fark nedir?
- Ricci skaleri nedir?
- Geodezik denklem nedir?
- Minkowski neden düz uzaydır?
- Schwarzschild neden vakum çözümüdür?
- de Sitter uzayı neyi temsil eder?
- T-duality ve Buscher dönüşümü temel olarak nedir?
- Torsiyon nedir?
- SymPy neden kullanıldı?
- QThread neden kullanıldı?
- Testlerde ne doğrulanıyor?

### 13.2. Bilmen Yeterli Olan Seviyede Formüller

Metrik:

```text
ds² = g_ij dx^i dx^j
```

Christoffel:

```text
Gamma^k_ij = 1/2 g^km (d_i g_jm + d_j g_im - d_m g_ij)
```

Einstein:

```text
G_ij = R_ij - 1/2 R g_ij
```

Geodezik:

```text
d²x^k/dtau² + Gamma^k_ij dx^i/dtau dx^j/dtau = 0
```

Torsiyon:

```text
T^k_ij = Gamma^k_ij - Gamma^k_ji
```

### 13.3. Kod Tarafında Bilmen Gereken Dosyalar

- `src/einstein_analyzer.py`: Ana uygulama.
- `HesaplamaThread`: Hesaplama motoru.
- `AnaPencere`: Arayüz.
- `buscher_transform`: T-duality dönüşümü.
- `_get_preset_data`: Hazır metrikler.
- `hesapla`: Kullanıcı girdilerini okuyup hesaplama thread'ini başlatan fonksiyon.
- `tests/test_smoke.py`: Temel testler.
- `tests/test_dimension_sweep.py`: Boyut, Buscher ve torsiyon testleri.

## 14. Projenin Güçlü Yanları

- Gerçek bir masaüstü uygulaması olarak çalışıyor.
- Paketlenmiş macOS `.app` çıktısı var.
- Sadece formül anlatımı değil, çalışan yazılım var.
- Hazır metrikler demo yapmayı kolaylaştırıyor.
- Sonuçlar matematiksel formatta okunabilir.
- Arka plan hesaplama ile UI donması azaltılıyor.
- Test dosyaları proje ciddiyetini artırıyor.
- T-duality ve torsiyon modülleri projeyi daha ileri seviyeye taşıyor.

## 15. Projenin Zayıf Yanları ve Nasıl Savunulur?

### Zayıf Yan: Yüksek boyutlarda yavaşlama

Savunma:

> Bu sembolik tensör hesaplarının doğal bir maliyeti var. Ben bunu azaltmak için seçilebilir çıktılar, yüksek boyut uyarısı, ağır hesapları otomatik kapatma ve arka plan thread yaklaşımı kullandım.

### Zayıf Yan: Web tabanlı değil

Savunma:

> Yerel sembolik hesaplar için masaüstü uygulaması daha kontrollü ve bağımsız çalışıyor. Ayrıca `.app` olarak paketlenebiliyor.

### Zayıf Yan: Sadeleştirme SymPy'ye bağlı

Savunma:

> Sembolik hesaplarda sadeleştirme motoru olarak SymPy kullanılıyor. Bu projede amaç yeni bir CAS motoru yazmak değil, bu motoru genel görelilik iş akışına uygun bir arayüzle kullanmak.

### Zayıf Yan: Sayısal grafik/simülasyon yok

Savunma:

> Projenin kapsamı sembolik tensör analizidir. Geodeziklerin sayısal çözümü ve grafik çizimi gelecek çalışma olarak eklenebilir.

## 16. Poster ve Video İçin Net Yapılacaklar Listesi

### Poster

- 70x100 cm dikey şablon aç.
- Times New Roman kullan.
- Sol üst Ankara Üniversitesi 80. Yıl logosu ekle.
- Sağ üst Mühendislik Fakültesi logosu ekle.
- Ortaya başlığı 56-64 punto koy.
- Öğrenci, danışman, bölüm bilgilerini ekle.
- Problem, amaç, yöntem, modüller, test, sonuç bölümlerini kısa yaz.
- Uygulama ekran görüntüsü ekle.
- Mimari akış diyagramı ekle.
- Video QR kodunu sağ alta koy.
- PDF olarak dışa aktar.
- Dosya adını `Proje No.pdf` yap.
- Danışman onayı al.
- 70x100 cm renkli çıktı al.

### Video

- 16:9, 1080p proje oluştur.
- 65 saniyelik akış hazırla.
- Ekran kaydını net al.
- Seslendirme metnini prova et.
- Gürültüsüz kayıt yap.
- Müzik varsa düşük seviyede kullan.
- Süreyi 30-75 saniye aralığında tut.
- `.mp4` olarak dışa aktar.
- Dosya adını `Proje No.mp4` yap.
- Danışman onayı al.
- e-Kampüs'e yükle.

## 17. Son Hazırlık Planı

### Sunumdan 3 Gün Önce

- Poster metinlerini son haline getir.
- Ekran görüntülerini al.
- QR kodu oluştur.
- Video senaryosunu kesinleştir.

### Sunumdan 2 Gün Önce

- Posteri PDF yap.
- Videoyu kaydet.
- Danışmana gönder.
- Gelen düzeltmeleri uygula.

### Sunumdan 1 Gün Önce

- Poster çıktısını al.
- Video dosyasını ve QR linkini tekrar test et.
- Uygulamanın çalıştığını kontrol et.
- Laptop şarj, adaptör ve yedek dosyaları hazırla.

### Sunum Günü

- `dist/TensorForge.app` çalışıyor mu kontrol et.
- Poster yanında olsun.
- 30 saniyelik kısa anlatımı ezbere bil.
- Demo akışını iki kez prova et.
- Jüri soru cevap listesini hızlıca gözden geçir.

## 18. Kısa Ezber Kartı

Proje cümlesi:

> TensorForge, metrik tensörden genel görelilikteki temel eğrilik tensörlerini sembolik olarak hesaplayan PyQt5 tabanlı masaüstü analiz uygulamasıdır.

Problem:

> Tensör hesapları elle uzun, karmaşık ve hata yapmaya açıktır.

Çözüm:

> Kullanıcı metrik girer, uygulama SymPy ile hesaplar ve sonuçları arayüzde gösterir.

Teknoloji:

> Python, PyQt5, SymPy, Matplotlib, PyInstaller.

Ana çıktılar:

> Christoffel, Riemann, Ricci, Ricci skaleri, Einstein, geodezik, invariantlar, T-duality, torsiyon.

Doğrulama:

> Minkowski, Schwarzschild, de Sitter, T-duality ve torsiyon testleri.

En güçlü cümle:

> Proje, genel görelilikteki sembolik tensör hesaplarını çalışan, paketlenebilir ve test edilmiş bir masaüstü uygulamasına dönüştürmektedir.
