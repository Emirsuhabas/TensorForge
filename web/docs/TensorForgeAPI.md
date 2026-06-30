# TensorForge

## Backend API Dokümantasyonu

**Ders:** YMH354 Web Tasarım ve Programlama  

**Teslim Türü:** Final Projesi API Dokümanı  

**Öğrenci Adı Soyadı:** [Öğrenci Adı Soyadı]  

**Tarih:** [Teslim Tarihi]  

**GitHub:** [GitHub Bağlantısı]  

[[PAGEBREAK]]

## İçindekiler

İçindekiler Word üzerinden güncellenmelidir.

## Şekiller Listesi

Şekiller Listesi Word üzerinden güncellenmelidir.

## Tablolar Listesi

Tablolar Listesi Word üzerinden güncellenmelidir.

[[PAGEBREAK]]

## 1. Dokümanın Amacı

Bu doküman, TensorForge uygulamasının Express tabanlı backend REST API yapısını resmi ve teknik biçimde tanımlamaktadır. Doküman; uç noktaların amaçlarını, erişim gereksinimlerini, istemci tarafında kullanılan akışları, güvenlik katmanlarını ve veri modellerini açıklamaktadır.

## 2. Genel API Mimarisi

TensorForge mimarisinde React frontend, REST API üzerinden Express backend ile iletişim kurmaktadır. Backend katmanı MongoDB Atlas ile kalıcı verileri yönetmekte, Python tensor engine üzerinden sembolik hesaplamaları başlatmakta ve Gemini API çağrılarını yalnızca sunucu tarafında yürütmektedir. JWT mekanizması korumalı rotalarda, rol tabanlı yetkilendirme ise yönetici uçlarında kullanılmaktadır.

## 3. Base URL Bilgisi

Yerel geliştirme ortamında frontend `http://localhost:5173`, backend `http://localhost:5010` ve API taban yolu `http://localhost:5010/api` adresinde çalışmaktadır. Yayın ortamında bu adresler dağıtım sağlayıcısına göre değişebilir.

## 4. Kimlik Doğrulama

Korumalı uçlar Authorization başlığı altında Bearer token beklemektedir. Token, kullanıcı giriş veya kayıt işlemi sonrasında döndürülür ve istemci tarafında saklanır. Yönetici uçları, JWT doğrulamasına ek olarak `admin` rolü kontrolü gerektirir.

```bash
Authorization: Bearer <JWT_TOKEN>
```

## 5. Standart Yanıt Yapısı

Başarılı işlemler çoğunlukla `success: true` alanını içeren JSON nesnesi ile döndürülmektedir. Hatalı işlemlerde `success: false` alanı ve açıklayıcı bir `message` alanı kullanılmaktadır. Bazı uçlarda ayrıca `details`, `code` veya `mode` gibi ek alanlar yer almaktadır.

```json
{
  "success": true,
  "message": "İşlem başarılı",
  "data": {}
}
```

```json
{
  "success": false,
  "message": "Hata mesajı"
}
```

## 6. Endpoint Özet Tablosu

| Grup | Method | Endpoint | Açıklama | Yetki |
|---|---|---|---|---|
| Health | GET | /api/health | Sistem sağlık durumu | Public |
| Auth | POST | /api/auth/register | Kullanıcı kaydı | Public |
| Auth | POST | /api/auth/login | Kullanıcı girişi | Public |
| Auth | POST | /api/auth/logout | Oturum sonlandırma | JWT |
| Auth | GET | /api/auth/me | Geçerli kullanıcı bilgisi | JWT |
| Calculation | POST | /api/calculations | Tensor hesaplama oluşturma | JWT |
| Calculation | GET | /api/calculations | Kullanıcının hesaplama listesi | JWT |
| Calculation | GET | /api/calculations/{id} | Hesaplama detayı | JWT |
| Calculation | DELETE | /api/calculations/{id} | Hesaplama silme | JWT |
| Dashboard | GET | /api/dashboard/stats | Kullanıcı dashboard özeti | JWT |
| AI | POST | /api/ai/explain | Hesaplama açıklaması | JWT |
| AI | POST | /api/ai/validate-input | Metrik girdi kontrolü | JWT |
| AI | POST | /api/ai/suggest-metric | Metrik önerisi | JWT |
| AI | POST | /api/ai/report-summary | Akademik özet üretimi | JWT |
| Admin | GET | /api/admin/stats | Yönetici istatistikleri | Admin |
| Admin | GET | /api/admin/users | Kullanıcı listesi | Admin |
| Admin | GET | /api/admin/calculations | Sistem genelinde hesaplamalar | Admin |
| Admin | GET | /api/admin/ai-interactions | AI kayıtları | Admin |
| Admin | GET | /api/admin/system | Sistem durumu | Admin |
| Admin | PATCH | /api/admin/users/{id}/role | Kullanıcı rol güncelleme | Admin |
| Admin | DELETE | /api/admin/calculations/{id} | Hesaplama silme | Admin |

## 7. Health API

### GET /api/health

Sistem sağlık durumunu, ortam bilgisini, veritabanı modunu ve AI yapılandırmasını döndürür. Uç nokta public olup geliştirme, sağlık kontrolü ve ön yüz durum göstergeleri tarafından kullanılmaktadır.

```json
{
  "success": true,
  "status": "ok",
  "service": "TensorForge API",
  "environment": "development",
  "database": {
    "mode": "mongodb",
    "connected": true,
    "configured": true,
    "status": "connected"
  },
  "ai": {
    "provider": "gemini",
    "model": "gemini-1.5-flash",
    "configured": true
  },
  "jwt": {
    "configured": true
  },
  "tensorEngine": {
    "configured": true
  }
}
```

```bash
curl http://localhost:5010/api/health
```

## 8. Auth API

Kimlik doğrulama grubu kullanıcı kaydı, giriş, çıkış ve geçerli kullanıcı bilgisini içerir.

### POST /api/auth/register



İstek gövdesi örneği:

```json
{
  "name": "Emir Süha Baş",
  "email": "user@example.com",
  "password": "StrongPassword123"
}
```

Bu uç nokta public olup JWT gerektirmez.

Başarılı yanıt örneği:

```json
{
  "token": "<JWT_TOKEN>",
  "user": {
    "id": "<USER_ID>",
    "name": "Emir Süha Baş",
    "email": "user@example.com",
    "role": "user"
  }
}
```

### POST /api/auth/login



İstek gövdesi örneği:

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123"
}
```

Bu uç nokta public olup JWT gerektirmez.

Başarılı yanıt örneği:

```json
{
  "token": "<JWT_TOKEN>",
  "user": {
    "id": "<USER_ID>",
    "name": "Emir Süha Baş",
    "email": "user@example.com",
    "role": "user"
  }
}
```

### POST /api/auth/logout

Token istemci tarafında temizlenir.

Çıkış uç noktası token iptal etmez; istemci tarafında token silinir.

Başarılı yanıt örneği:

```json
{
  "message": "Logged out. Remove the token on the client."
}
```

### GET /api/auth/me



Bu uç nokta JWT Bearer token gerektirir.

Başarılı yanıt örneği:

```json
{
  "user": {
    "id": "<USER_ID>",
    "name": "Emir Süha Baş",
    "email": "user@example.com",
    "role": "user"
  }
}
```

## 9. Calculation API

Hesaplama uçları, Python tensor engine üzerinden sembolik matematik sonuçlarını üretmekte ve ardından MongoDB'ye kayıt oluşturmaktadır.

### POST /api/calculations

Yetki gereksinimi: JWT gerekir.

İstek gövdesi örneği:

```json
{
  "title": "Minkowski calculation",
  "dimension": 4,
  "coordinates": [
    "t",
    "x",
    "y",
    "z"
  ],
  "metricMatrix": [
    [
      "-1",
      "0",
      "0",
      "0"
    ],
    [
      "0",
      "1",
      "0",
      "0"
    ],
    [
      "0",
      "0",
      "1",
      "0"
    ],
    [
      "0",
      "0",
      "0",
      "1"
    ]
  ],
  "selectedOutputs": [
    "inverseMetric",
    "christoffel",
    "riemann",
    "ricci",
    "ricciScalar",
    "einstein",
    "geodesic"
  ],
  "simplify": true
}
```

Yanıt, oluşturulan hesaplama kaydını ve engine çıktısını içerir. Bellek demo modunda `mode: "memory"` alanı da döner.

```json
{
  "calculation": {
    "id": "<CALCULATION_ID>",
    "title": "Minkowski calculation",
    "dimension": 4,
    "coordinates": [
      "t",
      "x",
      "y",
      "z"
    ],
    "selectedOutputs": [
      "inverseMetric",
      "christoffel",
      "ricciScalar"
    ],
    "status": "success"
  },
  "engine": {
    "status": "success",
    "metadata": {
      "calculationTimeMs": 42,
      "nonZeroComponents": 0
    }
  }
}
```

### GET /api/calculations

Yetki gereksinimi: JWT gerekir.

İstemci tarafı geçmiş ekranı için kullanılır.

```json
{
  "calculations": [],
  "mode": "mongodb"
}
```

### GET /api/calculations/{id}

Yetki gereksinimi: JWT gerekir.

```json
{
  "calculation": {
    "id": "<CALCULATION_ID>",
    "title": "Minkowski calculation"
  }
}
```

### DELETE /api/calculations/{id}

Yetki gereksinimi: JWT gerekir.

```json
{
  "message": "Calculation deleted."
}
```

## 10. Dashboard API

### GET /api/dashboard/stats

Dashboard istatistikleri, kullanıcının kendi hesaplama ve AI kayıtları üzerinden dinamik olarak hesaplanmaktadır. Sabit grafik verisi kullanılmamaktadır.

Başarılı yanıt örneği:

```json
{
  "dataMode": "mongodb",
  "totalCalculations": 3,
  "avgCalculationTime": 128,
  "aiExplanationCount": 1,
  "aiStats": {
    "totalAIInteractions": 2,
    "explanationCount": 1,
    "validationCount": 1,
    "suggestionCount": 0,
    "reportSummaryCount": 0,
    "latestAIInteractionDate": "2026-05-29T12:00:00.000Z",
    "mostUsedAIFeature": "explain"
  },
  "outputDistribution": [
    {
      "name": "christoffel",
      "value": 3
    }
  ],
  "dimensionDistribution": [
    {
      "name": "4D",
      "value": 2
    }
  ],
  "statusRatio": [
    {
      "name": "success",
      "value": 3
    }
  ],
  "recentCalculations": []
}
```

## 11. AI API

AI uçları yalnızca backend üzerinden çalışır. Frontend, Gemini veya OpenAI anahtarlarına doğrudan erişmez. AI işlemleri sonuç açıklama, girdi doğrulama, metrik önerisi ve rapor özeti üretimi için kullanılır.

### POST /api/ai/explain

Yetki gereksinimi: JWT gerekir.

İstek gövdesi örneği:

```json
{
  "calculationId": "<CALCULATION_ID>",
  "level": "student"
}
```

```json
{
  "success": true,
  "data": {
    "summary": "Ricci tensörü sıfırdır ve bu durum uygun varsayımlar altında vakum çözümlerle uyumlu olabilir.",
    "interpretation": "Sembolik motor çıktısı eğitsel dille yorumlanmıştır.",
    "importantComponents": [
      "Ricci tensörü",
      "Ricci skaleri"
    ],
    "physicalMeaning": "Çıktı, eğrilik bileşenlerinin fiziksel yorumunu destekler.",
    "warnings": [
      "AI yorumu sembolik doğrulamanın yerini almaz."
    ],
    "latexFriendlyExplanation": "Ricci tensörü için ..."
  }
}
```

### POST /api/ai/validate-input

Yetki gereksinimi: JWT gerekir.

İstek gövdesi örneği:

```json
{
  "dimension": 4,
  "coordinates": [
    "t",
    "x",
    "y",
    "z"
  ],
  "metricMatrix": [
    [
      "-1",
      "0",
      "0",
      "0"
    ],
    [
      "0",
      "1",
      "0",
      "0"
    ],
    [
      "0",
      "0",
      "1",
      "0"
    ],
    [
      "0",
      "0",
      "0",
      "1"
    ]
  ]
}
```

```json
{
  "success": true,
  "data": {
    "isLikelyValid": true,
    "issues": [],
    "suggestions": [],
    "detectedMetricType": "Minkowski metric",
    "coordinateNotes": "t, x, y, z koordinatları 4 boyutlu giriş için kullanılıyor.",
    "symmetryCheck": "Metrik simetrik görünüyor."
  }
}
```

### POST /api/ai/suggest-metric

Yetki gereksinimi: JWT gerekir.

İstek gövdesi örneği:

```json
{
  "topic": "4D Minkowski",
  "dimension": 4,
  "language": "tr"
}
```

```json
{
  "success": true,
  "data": {
    "title": "4D Minkowski Metriği",
    "dimension": 4,
    "coordinates": [
      "t",
      "x",
      "y",
      "z"
    ],
    "metricMatrix": [
      [
        "-1",
        "0",
        "0",
        "0"
      ],
      [
        "0",
        "1",
        "0",
        "0"
      ],
      [
        "0",
        "0",
        "1",
        "0"
      ],
      [
        "0",
        "0",
        "0",
        "1"
      ]
    ],
    "description": "Düz uzay-zaman için standart Minkowski metriği.",
    "assumptions": [
      "c = 1 birimi kullanılmıştır."
    ],
    "recommendedOutputs": [
      "inverseMetric",
      "christoffel",
      "riemann",
      "ricci",
      "ricciScalar",
      "einstein",
      "geodesic"
    ]
  }
}
```

### POST /api/ai/report-summary

Yetki gereksinimi: JWT gerekir.

İstek gövdesi örneği:

```json
{
  "calculationId": "<CALCULATION_ID>"
}
```

```json
{
  "success": true,
  "data": {
    "title": "Tensor hesaplama özeti",
    "shortSummary": "Kısa akademik özet.",
    "method": "Python tensor engine ve backend AI servisi birlikte kullanılmıştır.",
    "results": "Hesaplama sonuçları özetlenmiştir.",
    "interpretation": "Rapor metnine eklenebilir yorum.",
    "possibleUseInReport": "Yöntem ve bulgular bölümünde kullanılabilir."
  }
}
```

## 12. Admin API

Yönetici uçları JWT doğrulamasına ek olarak admin rolü kontrolü gerektirir. Normal kullanıcılar bu uçlara erişemediğinde 403 Forbidden yanıtı döner.

### GET /api/admin/stats

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "data": {
    "totalUsers": 8,
    "totalCalculations": 44,
    "totalAIInteractions": 9,
    "successfulCalculations": 39,
    "failedCalculations": 5,
    "latestUsers": [],
    "latestCalculations": [],
    "calculationsByDimension": [],
    "aiUsageByType": [],
    "database": {
      "mode": "mongodb",
      "connected": true
    },
    "ai": {
      "provider": "gemini",
      "configured": true
    },
    "tensorEngine": {
      "configured": true
    },
    "statusRatio": []
  }
}
```

### GET /api/admin/users

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "data": [],
  "page": 1,
  "limit": 25,
  "total": 0
}
```

### GET /api/admin/calculations

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "data": [],
  "page": 1,
  "limit": 25,
  "total": 0
}
```

### GET /api/admin/ai-interactions

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "data": [],
  "message": "AI etkileşim modeli bulunamadı veya henüz kayıt yok."
}
```

### GET /api/admin/system

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "data": {
    "databaseMode": "mongodb",
    "databaseConnected": true,
    "aiConfigured": true,
    "jwtConfigured": true,
    "tensorEngineConfigured": true,
    "nodeEnvironment": "development",
    "uptime": 1234.56
  }
}
```

### PATCH /api/admin/users/{id}/role

Yetki gereksinimi: Admin.

İstek gövdesi örneği:

```json
{
  "role": "admin"
}
```

Başarılı yanıt örneği:

```json
{
  "success": true,
  "user": {
    "id": "<USER_ID>",
    "name": "Example User",
    "email": "user@example.com",
    "role": "admin"
  }
}
```

### DELETE /api/admin/calculations/{id}

Yetki gereksinimi: Admin.

Başarılı yanıt örneği:

```json
{
  "success": true,
  "message": "Hesaplama silindi."
}
```

## 13. Veri Modelleri

TensorForge uygulamasında MongoDB üzerinde saklanan temel koleksiyonlar aşağıda özetlenmiştir.

| Model | Temel Alanlar | Açıklama |
|---|---|---|
| User | name, email, passwordHash, role | Kullanıcı hesabı ve rol bilgisi. |
| Calculation | userId, title, dimension, coordinates, metricMatrix, selectedOutputs, results, status, calculationTimeMs | Tensor hesaplama kaydı. |
| AIInteraction | userId, calculationId, type, provider, model, promptPreview, response, status | AI etkileşim kaydı. |
| AIExplanation | userId, calculationId, type, prompt, response, provider | Yardımcı şema / arşiv amaçlı model. |

## 14. Hata Kodları

| Status Code | Anlamı | Örnek Senaryo |
|---|---|---|
| 200 | İşlem başarılı | İstek doğru işlendi. |
| 201 | Kaynak oluşturuldu | Kayıt veya hesaplama başarılı. |
| 400 | Hatalı istek | Doğrulama başarısız. |
| 401 | Yetkilendirme gerekli | Token eksik veya geçersiz. |
| 403 | Erişim reddedildi | Admin rolü yok. |
| 404 | Kaynak bulunamadı | Hesaplama veya kullanıcı bulunamadı. |
| 500 | Sunucu hatası | Beklenmeyen çalışma zamanı hatası. |
| 503 | AI servisi yapılandırılmamış | Gemini/OpenAI anahtarı yok. |
| 504 | AI zaman aşımı | AI yanıtı süresi aşıldı. |

## 15. Örnek API Kullanım Senaryosu

Aşağıdaki örnek akış, uç noktaların birlikte nasıl kullanıldığını göstermektedir.

```bash
# 1. Kullanıcı girişi
curl -X POST http://localhost:5010/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "StrongPassword123"
  }'

# 2. Token ile hesaplama oluşturma
curl -X POST http://localhost:5010/api/calculations \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Minkowski calculation",
    "dimension": 4,
    "coordinates": ["t", "x", "y", "z"],
    "metricMatrix": [["-1","0","0","0"],["0","1","0","0"],["0","0","1","0"],["0","0","0","1"]],
    "selectedOutputs": ["inverseMetric","christoffel","ricciScalar","einstein","geodesic"]
  }'

# 3. AI ile açıklama alma
curl -X POST http://localhost:5010/api/ai/explain \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "calculationId": "<CALCULATION_ID>", "level": "student" }'

# 4. Dashboard verisini çekme
curl http://localhost:5010/api/dashboard/stats \
  -H "Authorization: Bearer <JWT_TOKEN>"

# 5. Admin sistem durumunu görüntüleme
curl http://localhost:5010/api/admin/system \
  -H "Authorization: Bearer <JWT_TOKEN>"
```

## 16. OpenAPI Dokümantasyonu

Aşağıdaki bölüm, OpenAPI biçiminde makine tarafından okunabilir API tanımı üretmek için kullanılmıştır. `openapi.yaml` ve `openapi.json` dosyaları aynı kaynaktan oluşturulmuştur.

## 17. Sonuç

TensorForge backend API yapısı; kullanıcı kimlik doğrulama, tensor hesaplama yönetimi, dinamik dashboard verileri, backend taraflı AI entegrasyonu, yönetici işlemleri ve sağlık izleme bileşenlerini bir araya getirmektedir.
