# Open WebUI bağlantısı

Compose yapılandırması Open WebUI'yi Ollama'ya ve yeni API'yi OpenAI-uyumlu bağlantı olarak bağlar. Servisleri başlatın:

```bash
docker compose up --build -d
```

Open WebUI'yi <http://localhost:8080> adresinde açın. **Admin Panel → Settings → Connections → OpenAI** bölümünde aşağıdaki bağlantıyı ekleyin (Compose ortam değişkenleri bunu otomatik kaydederse bağlantı zaten listelenir):

- **Base URL:** `http://learning-api:8000/v1` (Open WebUI Compose ağındayken) veya Docker dışından erişirken `http://localhost:8000/v1`
- **API key:** `local-only` (yerel demo değeri; API anahtar doğrulaması etkin değildir)
- **Model:** `power-platform-agent`

Model API isteklerini `/v1/chat/completions` üzerinden alır; son kullanıcı mesajına göre mevcut prompt'lardan bir uzman seçer. İlerleme bilgisi için API'nin `/api/chat` endpoint'ini, durum sorgusu için `/api/progress/{request_id}` endpoint'ini kullanın. Open WebUI'den doğrudan Ollama modelini kullanmak için mevcut Ollama bağlantısı da kullanılabilir.

Hızlı API kontrolü:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/v1/models
curl -X POST http://localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Power Apps için başlangıç öğrenme planı hazırla"}'
```

API şu anda yerel geliştirme içindir; kimlik doğrulaması veya TLS sağlamaz. Portu güvenilmeyen ağlara açmayın.
