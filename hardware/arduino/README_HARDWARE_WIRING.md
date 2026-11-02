# دليل توصيل عتاد PLANTIQ وبرمجة الأردوينو (Hardware Wiring & Integration Guide)

> **المرجع:** متوافق مع قائمة القطع في `doc/photo` وكود الفيرموير `hardware/arduino/plantiq_node.ino`

---

## 1. جدول توصيل الأسلاك والقطع (Wiring Pinout Table)

| اسم الحساس / القطعة | نوع الإشارة | الطرف في الأردوينو (Mega / Uno) | الطرف في ESP32 | التغذية (VCC / GND) | ملاحظات التوصيل |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Capacitive Soil Moisture Sensor** | تناظري (Analog) | **A0** | **GPIO 34 (ADC1)** | 3.3V أو 5V / GND | قياس رطوبة التربة دون تآكل |
| **Soil pH Electrode Board** | تناظري (Analog) | **A1** | **GPIO 35 (ADC1)** | 5V / GND | بوردة محول إشارة الـ pH |
| **Soil EC Sensor (الملوحة)** | تناظري (Analog) | **A2** | **GPIO 32 (ADC1)** | 5V / GND | بوردة قياس التوصيل الكهربائي |
| **SHT31 / DHT22 (حرارة ورطوبة الجو)** | رقمي (Digital) | **D5** | **GPIO 4** | 3.3V / GND | مقاومة سحب 10k بين VCC و DATA |
| **Waterproof DS18B20 (حرارة التربة)** | OneWire رقمي | **D6** | **GPIO 18** | 3.3V / GND | مقاومة 4.7k بين VCC و Data |
| **mmWave Radar (HLK-LD2410C)** | رقمي (Out/PIR) | **D7** | **GPIO 19** | 5V / GND | يخرج إشارة HIGH عند كشف الحركة |
| **RS485 Modbus Module (MAX485)** | Serial تسلسلي | **RO -> D2 (RX1)**<br>**DI -> D3 (TX1)**<br>**DE+RE -> D4** | **RO -> GPIO 16 (RX2)**<br>**DI -> GPIO 17 (TX2)**<br>**DE+RE -> GPIO 5** | 5V / GND | موصل بحساس NPK الصناعي 7-in-1 (A إلى A، B إلى B) |
| **Acoustic Deterrent (Speaker/Horn)** | PWM / رقمي | **D9** | **GPIO 25 (DAC/PWM)** | 5V / GND عبر ترانزستور أو مكبر صوت | إصدار ترددات طرد الطيور والآفات |

---

## 2. هيكل حزمة البيانات (JSON Telemetry Payload)

يرسل الأردوينو / ESP32 حزمة بيانات موحدة عبر المسار السحابي:
`POST /api/soil/telemetry`

```json
{
  "device_id": "SN-101",
  "moisture": 45.2,
  "temperature": 28.1,
  "humidity": 62.5,
  "ph": 6.50,
  "ec": 1.85,
  "nitrogen": 72.0,
  "phosphorus": 58.0,
  "potassium": 85.0,
  "motion_detected": false,
  "battery_level": 96
}
```

---

## 3. طريقة الإرسال من الأردوينو إلى السيرفر

### الخيار 1: باستخدام ESP32 (الاتصال المباشر عبر الواي فاي WiFi)
يحتوي ESP32 على مكتبة `HTTPClient`:
```cpp
#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://192.168.1.10:5000/api/soil/telemetry";

void sendJsonToCloud(String jsonPayload) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");
    int httpResponseCode = http.POST(jsonPayload);
    Serial.print("HTTP Response code: ");
    Serial.println(httpResponseCode);
    http.end();
  }
}
```

### الخيار 2: باستخدام Arduino Mega + وحدة ESP8266 (عبر أوامر AT Commands)
يتم ربط ESP8266 بمنفذ Serial آخر بالأردوينو وإرسال بيانات الـ HTTP POST.

### الخيار 3: الاختبار والتوصيل المباشر بالكمبيوتر (USB Serial Bridge)
يمكن للأردوينو إرسال سطر الـ JSON عبر منفذ الـ USB Serial، ويقوم سكريبت بسيط (`scripts/serial_bridge.py`) بقراءة السيريال وإعادة إرساله لسيرفر Flask المحلي في ثانية واحدة.

---

## 4. استجابة الموقع وجوال المزارع للبيانات

بمجرد وصول الحزمة إلى الباك إند:
1. **تحديث شاشة التربة بالموقع:** يرتفع أو ينخفض مؤشر الرطوبة، والحرارة، ورطوبة الجو، والـ pH، وملوحة التربة (EC)، ومستويات NPK تلقائياً.
2. **فحص الحدود الآمنة:**
   - إذا كانت الرطوبة أقل من 30% $\rightarrow$ يتم توليد تنبيه فوري: *"Low Soil Moisture"*.
   - إذا تجاوزت الملوحة (EC) 3.8 mS/cm $\rightarrow$ يتم توليد تنبيه: *"Elevated Soil Salinity"*.
   - إذا رصد الرادار حركة $\rightarrow$ يتم تشغيل جهاز الردع الصوتي تلقائياً وتسجيل حدث رصد الآفات.
3. **العرض على جوال المزارع:** تظهر جميع القراءات والإنذارات على لوحة تحكم الجوال المتجاوبة باللغة العربية، ويمكنه طلب استشارة زراعية من خبير الذكاء الاصطناعي (Gemini 3.8 Flash).

