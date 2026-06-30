# TensorForge Integration

## Amaç

TensorForge içindeki yapay zeka sistemi genel sohbet botu değildir. AI, sembolik tensor motorundan gelen sonuçları öğrenciye açıklamak, metrik girdisini kavramsal olarak kontrol etmek, bilinen metrik şablonları önermek ve hesaplamadan rapor özeti üretmek için kullanılır.

## Sağlayıcı

Backend `AI_PROVIDER` değişkenine göre Gemini veya OpenAI kullanır.

- `AI_PROVIDER=gemini` için `GEMINI_API_KEY`
- `AI_PROVIDER=openai` için `OPENAI_API_KEY`

API anahtarı yalnızca `server/.env` dosyasında tutulur. React tarafında sağlayıcı anahtarı yoktur.

AI key yoksa sistem çökmez. Provider gerektiren endpoint'ler şu kontrollü hatayı döndürür:

```json
{
  "success": false,
  "message": "AI servisi yapılandırılmamış. Lütfen server/.env içine GEMINI_API_KEY veya OPENAI_API_KEY ekleyin.",
  "code": "AI_NOT_CONFIGURED"
}
```

## Neden Backend Üzerinden

- API anahtarları tarayıcıya gönderilmez.
- JWT ile kullanıcı doğrulanır.
- Kullanıcı yalnızca kendi hesaplaması için açıklama alabilir.
- Prompt boyutu sınırlandırılır.
- AI etkileşimleri MongoDB üzerinde `AIInteraction` koleksiyonuna kaydedilir.
- Dashboard gerçek AI kullanım istatistiklerini gösterebilir.

## AI Özellikleri

1. `POST /api/ai/explain`: kayıtlı tensor hesaplamasını Türkçe açıklar.
2. `POST /api/ai/validate-input`: metrik matrisini deterministik kurallar ve AI yorumu ile kontrol eder.
3. `POST /api/ai/suggest-metric`: bilinen metrik şablonu önerir.
4. `POST /api/ai/report-summary`: hesaplama için kısa akademik rapor metni üretir.

## Prompt Yapısı

Prompt dosyası: `server/src/utils/aiPrompts.js`

Promptlar şunları içerir:

- AI rolü: bilimsel ve eğitsel tensor asistanı
- Kaynak: sembolik Python/SymPy tensor motoru
- Kural: hesaplama sonucu uydurma, sadece verilen çıktıyı yorumla
- Dil: varsayılan Türkçe
- Çıktı: strict JSON
- Uyarı: AI yorumu matematiksel ispat yerine geçmez

## Veri Akışı

1. Kullanıcı giriş yapar.
2. Kullanıcı Calculator sayfasında metrik girip hesaplar.
3. Backend Python tensor engine scriptini çalıştırır.
4. Hesaplama MongoDB’ye kaydedilir.
5. Kullanıcı `AI ile Açıkla` butonuna basar.
6. React sadece `/api/ai/explain` backend endpoint’ini çağırır.
7. Backend hesaplamayı kullanıcı sahipliğiyle bulur.
8. Backend provider API çağrısını yapar.
9. AI cevabı güvenli JSON olarak ayrıştırılır.
10. `AIInteraction` kaydı oluşturulur.
11. Cevap React’te dinamik panel olarak gösterilir.

## Güvenlik Önlemleri

- Tüm AI endpoint’leri JWT korumalıdır.
- Hesaplama açıklaması için `userId` sahiplik kontrolü yapılır.
- Provider anahtarları frontend’e çıkmaz.
- Prompt verisi `AI_MAX_INPUT_CHARS` ile sınırlandırılır.
- Timeout `AI_TIMEOUT_MS` ile kontrol edilir.
- Hatalı veya JSON olmayan AI cevapları güvenli fallback yapısıyla döndürülür.
- Torsion, T-Duality ve Buscher çıktıları filtrelenir.

## Örnek İstek

```json
POST /api/ai/explain
Authorization: Bearer <token>

{
  "calculationId": "mongo_calculation_id",
  "level": "student"
}
```

## Örnek Cevap

```json
{
  "success": true,
  "data": {
    "summary": "Bu hesaplama 4 boyutlu bir metrik için temel eğrilik çıktılarını üretmiştir.",
    "interpretation": "Ricci tensörünün sıfır olması belirli koşullarda vakum çözümüyle ilişkilendirilebilir.",
    "importantComponents": ["Ricci tensor bileşenleri sıfır"],
    "physicalMeaning": "Sonuç, seçilen koordinatlar ve varsayımlar altında yorumlanmalıdır.",
    "warnings": ["AI yorumu sembolik doğrulamanın yerine geçmez."],
    "latexFriendlyExplanation": "R_{ij}=0 ..."
  }
}
```

## Ekran Görüntüsü Kontrol Listesi

- Login ekranı
- Calculator üzerinde metrik girişi
- Hesaplama sonucu
- `AI ile Açıkla` paneli
- AI Assistant `Metrik Öner` sekmesi
- Dashboard AI kullanım özeti

## Final Video Demo Akışı

1. Giriş yap.
2. Calculator sayfasını aç.
3. 4D Minkowski veya Schwarzschild presetini seç.
4. `Hesapla` butonuna bas.
5. Sonuçları göster.
6. `AI ile Açıkla` butonuna bas.
7. AI açıklamasını göster.
8. AI Assistant sayfasına geç.
9. Schwarzschild metric önerisi iste.
10. `Hesaplayıcıya Aktar` ile Calculator formuna gönder.
11. Dashboard sayfasında AI kullanım sayısını göster.

## Manuel Test

1. `cd server && npm run dev`
2. `cd client && npm run dev`
3. Kullanıcı oluştur ve giriş yap.
4. Bir hesaplama oluştur.
5. Calculator sonucunda `AI ile Açıkla` butonunu dene.
6. AI Assistant içinde metrik önerisi al.
7. Dashboard’da AI kullanım istatistiklerini kontrol et.

AI yapılandırmasını kontrol etmek için:

```bash
cd server
npm run check:env
curl http://localhost:5000/api/health
```

## Bilinen Sınırlamalar

- API key yoksa provider gerektiren açıklama ve rapor endpoint’leri kontrollü hata döndürür.
- Bilinen metrik önerilerinde backend deterministic preset kullanabilir.
- AI çıktısı eğitim amaçlıdır; bilimsel kesinlik için sembolik motor sonucu ve literatür kontrolü gerekir.
