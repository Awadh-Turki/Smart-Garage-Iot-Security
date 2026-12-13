# Smart Garage & Security System (IoT)
# نظام الكراج الذكي والأمن السحابي (إنترنت الأشياء)

An IoT-based home parking management and anti-theft security system built with **Raspberry Pi Pico W** and **MicroPython**. It monitors vehicle presence and human motion in real time, displaying status locally on an LCD/LED while streaming live telemetry to **ThingsBoard Cloud** via **MQTT**.

نظام ذكي لإدارة مواقف السيارات وحماية الكراج مبني على متحكم **Raspberry Pi Pico W** ولغة **MicroPython**. يقوم النظام بمراقبة وجود السيارة ورصد أي حركة غير مصرح بها لحظياً، ويعرض الحالة محلياً على شاشة LCD مع إضاءة تنبيه، بالتزامن مع إرسال البيانات السحابية لحظياً عبر بروتوكول **MQTT** إلى منصة **ThingsBoard**.

---

## Live Interactive Simulation | تجربة المحاكاة التفاعلية

You can run and test the complete circuit directly in your browser on Wokwi:  
يمكنك تشغيل وتجربة الدائرة الكهربائية والكود مباشرة عبر المتصفح من خلال منصة Wokwi:

🔗 **[Open Wokwi Simulation | افتح محاكاة المشروع على Wokwi](https://wokwi.com/projects/450692081441253377)**

---

## Key Features | أبرز المميزات

- **Smart Parking Detection | رصد حالة الموقف:**
  Uses an **HC-SR04 Ultrasonic Sensor** to measure distance continuously; flags the slot as `BUSY` when a vehicle is detected under **10 cm**, and `FREE` otherwise.
  يستخدم حساس المسافة فوق الصوتي (**HC-SR04**) لقياس المسافة لحظياً؛ يحدد حالة الموقف كـ `BUSY` عند رصد جسم على مسافة أقل من **10 سم**، و`FREE` في حال خلو الموقف.

- **Anti-Theft Motion Security | نظام الأمان وكشف الحركة:**
  Integrates a **PIR Motion Sensor (HC-SR501)** to detect infrared changes from human movement, triggering a red **LED Alarm** and switching security status to `ALARM!`.
  يعتمد على حساس الحركة (**PIR HC-SR501**) لرصد الحركة البشرية وتفعيل لمبة الإنذار الحمراء مع تحويل حالة الأمان إلى `ALARM!`.

- **Local Real-Time Feedback | العرض المحلي الفوري:**
  Updates a **16x2 I2C LCD** screen continuously with live distance in centimeters, parking availability, and security status.
  تحديث مستمر لشاشة **LCD (16x2 I2C)** لعرض المسافة بالسنتيمتر، وحالة الموقف، وحالة الأمان بشكل مباشر.

- **Cloud IoT Telemetry (MQTT) | الربط السحابي (MQTT):**
  Connects via Wi-Fi (`STA_IF`) and publishes structured JSON telemetry (`distance`, `park_status`, `motion_status`, `led_state`) every **2 seconds** to **ThingsBoard Cloud** (`v1/devices/me/telemetry`) with automatic reconnection handling.
  يتصل بالإنترنت عبر الواي فاي ويرسل قراءات الحساسات بصيغة JSON كل **ثانيتين** إلى منصة **ThingsBoard** عبر بروتوكول MQTT مع إعادة اتصال تلقائية عند الانقطاع.

---

## Hardware & Pinout | المكونات والتوصيلات

| Component / المكون | Role / الوظيفة | Pico W Pin / المنفذ |
| :--- | :--- | :--- |
| **Raspberry Pi Pico W** | Main Wi-Fi Microcontroller / المتحكم الرئيسي | — |
| **Ultrasonic (HC-SR04)** | Distance & Parking Detection / قياس المسافة والموقف | `Trig → GP3`, `Echo → GP2` |
| **PIR Sensor (HC-SR501)** | Human Motion Detection / استشعار الحركة | `Out → GP16` |
| **Red LED (330Ω Resistor)** | Visual Security Alarm / إنذار ضوئي للحركة | `Anode (+) → GP15` |
| **LCD 16x2 (I2C)** | Local Status Display / شاشة العرض المحلية | `SDA → GP0`, `SCL → GP1` |

---

## Repository Structure | هيكل الملفات

```text
smart-garage-iot-security/
├── docs/
│   ├── Project_Report.pdf    # Technical documentation & circuit schematic | التقرير التقني ومخطط الدائرة
│   ├── Presentation.pdf      # Project overview slides | العرض التقديمي للمشروع
│   └── Certificate.pdf       # Project achievement certificate | شهادة إنجاز المشروع
├── main.py                   # MicroPython source code (MQTT + I2C LCD drivers) | كود التشغيل الرئيسي
└── README.md                 # Bilingual documentation | ملف التوثيق باللغتين
