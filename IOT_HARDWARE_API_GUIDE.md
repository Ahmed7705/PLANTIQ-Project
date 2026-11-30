# دليل ربط الجهاز الفعلي بمنصة PlantIQ عبر الـ API (أونلاين)

هذا الدليل مخصص لمهندسة إنترنت الأشياء والعتاد لربط وحدة **PlantIQ (`PIQ-2026-001`)** مباشرةً بقاعدة البيانات السحابية وعرض القراءات والصور لحظياً على الموقع.

---

## 1. الإعدادات الأساسية والمصادقة

| الإعداد | القيمة |
| :--- | :--- |
| **الرابط الأساسي (Base URL)** | `https://plantiq-three.vercel.app` |
| **الرقم التسلسلي للجهاز (`device_id`)** | `PIQ-2026-001` |
| **ترويسة المصادقة (Header)** | `X-Device-Key: <YOUR_IOT_DEVICE_KEY>` |
| **نوع المحتوى (Content-Type)** | `application/json` *(أو `multipart/form-data` عند رفع ملف صورة خام)* |

> **ملاحظة أمنية:** يمكنك نسخ قيمة مفتاح `X-Device-Key` الحية مباشرةً بعد تسجيل الدخول من داخل الموقع عبر شاشة **تعليمات ربط الجهاز (`#/iot-guide`)**، أو تمريرها داخل الجسم كحقل `"api_key"`.

---

## 2. روابط إرسال البيانات من الجهاز إلى قاعدة البيانات

### الرابط (1): إرسال قراءات مقياس التربة وتحديد المحاصيل المناسبة
- **الطريقة والرابط:** `POST https://plantiq-three.vercel.app/api/iot/soil`
- **الوظيفة:** يحفظ قراءات مسبار التربة في جدول `sensor_data` ويعيد فوراً نوع التربة ونواقصها والمحاصيل المناسبة وغير المناسبة لعرضها على شاشة الجهاز.

**شكل الإرسال (JSON Body):**
```json
{
  "device_id": "PIQ-2026-001",
  "moisture": 47.5,
  "temperature": 26.8,
  "humidity": 58.0,
  "ph": 6.6,
  "ec": 1.65,
  "nitrogen": 78.0,
  "phosphorus": 61.0,
  "potassium": 86.0,
  "battery_level": 96
}
```

**شكل الاستجابة (Response 201):**
```json
{
  "success": true,
  "record_id": 105,
  "device_id": "PIQ-2026-001",
  "crop_suitability": {
    "soil_type_ar": "تربة طينية رملية خصبة متوازنة",
    "deficiencies_ar": ["العناصر الغذائية (NPK) والحموضة متوازنة وجاهزة للزراعة"],
    "suitable_list_ar": ["الذرة", "الطماطم", "التفاح", "الخزامى السعودية", "القمح"],
    "unsuitable_list_ar": ["المانجو", "الريحان"],
    "screen_display_ar": "تربة طينية رملية خصبة متوازنة | يناسبها: الذرة، الطماطم، التفاح، الخزامى السعودية، القمح | لا يناسبها: المانجو، الريحان"
  }
}
```

---

### الرابط (2): إرسال رصد الطيور/الحيوانات وتفعيل الردع الصوتي
- **الطريقة والرابط:** `POST https://plantiq-three.vercel.app/api/iot/pest`
- **الوظيفة:** يسجل اكتشاف الطائر أو الحيوان وتفعيل الموجة الصوتية الترددية/فوق الصوتية (غير المسموعة للبشر) في جدول `pest_detections` والتنبيهات.

**شكل الإرسال (JSON Body):**
```json
{
  "device_id": "PIQ-2026-001",
  "camera_name": "PIQ-2026-001 • AI Cam",
  "pest_type": "Bird (Sparrow Flock)",
  "confidence": 92.4,
  "threat_level": "HIGH",
  "sound_pattern": "Pattern B (Falcon Predator Call + 22.5 kHz Ultrasonic)",
  "duration_seconds": 15,
  "acoustic_deterrent_triggered": true
}
```

---

### الرابط (3): إرسال تشخيص كاميرا صحة النبات (صورة أو نتيجة مباشرة)
- **الطريقة والرابط:** `POST https://plantiq-three.vercel.app/api/iot/plant-health`
- **الوظيفة:** يستقبل إما صورة النبتة (`image_base64` أو ملف `image`) ليحللها الذكاء الاصطناعي تلقائياً، أو نتيجة التشخيص المباشرة، ويحفظ التشخيص وطريقة العلاج في `plant_health`.

**خيار (أ) إرسال JSON بنتيجة التشخيص أو صورة Base64:**
```json
{
  "device_id": "PIQ-2026-001",
  "plant_type": "Tomato",
  "disease_name": "Early Blight",
  "health_status": "DISEASED",
  "confidence": 94.2,
  "recommendation": "تقليل مستوى التسميد، إزالة الأوراق المصابة، وسقاية الجذور لمدة 3 أيام."
}
```
*(أو استبدال حقول التشخيص بحقل `"image_base64": "<BASE64_JPEG>"` ليقوم الخادم بتشخيص الصورة تلقائياً).*

**خيار (ب) رفع ملف صورة مباشر من الكاميرا (`cURL Multipart`):**
```bash
curl -X POST "https://plantiq-three.vercel.app/api/iot/plant-health" \
  -H "X-Device-Key: <YOUR_IOT_DEVICE_KEY>" \
  -F "device_id=PIQ-2026-001" \
  -F "plant_type=Tomato" \
  -F "image=@leaf_capture.jpg"
```

---

### الرابط (4): تحديث نبض اتصال الجهاز والبطارية والطاقة الشمسية
- **الطريقة والرابط:** `POST https://plantiq-three.vercel.app/api/iot/heartbeat`

```json
{
  "device_id": "PIQ-2026-001",
  "status": "ONLINE",
  "battery_level": 96,
  "solar_charging": true,
  "signal_rssi": -56,
  "firmware_version": "v2.1.0"
}
```

---

### الرابط (5): التحقق من آخر القراءات المحفوظة للجهاز
- **الطريقة والرابط:** `GET https://plantiq-three.vercel.app/api/iot/status?device_id=PIQ-2026-001`
- **الترويسة:** `X-Device-Key: <YOUR_IOT_DEVICE_KEY>`

---

## 3. كود جاهز لمتحكم `ESP32` (Arduino C++)

```cpp
#include <WiFi.h>
#include <HTTPClient.h>

const char* WIFI_SSID   = "YOUR_WIFI_NAME";
const char* WIFI_PASS   = "YOUR_WIFI_PASSWORD";
const char* API_URL     = "https://plantiq-three.vercel.app/api/iot/soil";
const char* DEVICE_KEY  = "<YOUR_IOT_DEVICE_KEY>";

void sendSoilReading(float moisture, float temp, float ph, float ec, float n, float p, float k) {
  if (WiFi.status() != WL_CONNECTED) return;

  HTTPClient http;
  http.begin(API_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Device-Key", DEVICE_KEY);

  String body = "{";
  body += "\"device_id\":\"PIQ-2026-001\",";
  body += "\"moisture\":" + String(moisture, 1) + ",";
  body += "\"temperature\":" + String(temp, 1) + ",";
  body += "\"ph\":" + String(ph, 2) + ",";
  body += "\"ec\":" + String(ec, 2) + ",";
  body += "\"nitrogen\":" + String(n, 0) + ",";
  body += "\"phosphorus\":" + String(p, 0) + ",";
  body += "\"potassium\":" + String(k, 0) + ",";
  body += "\"battery_level\":96";
  body += "}";

  int code = http.POST(body);
  String response = http.getString(); // يحتوي على المحاصيل المناسبة لشاشة الجهاز
  Serial.println(code);
  Serial.println(response);
  http.end();
}
```
