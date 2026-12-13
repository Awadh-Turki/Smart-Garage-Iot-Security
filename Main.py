import network
import time
import machine
from machine import Pin, I2C
import socket
import struct
import json

# ==============================================================================
# 1. إعدادات المستخدم (عدل هنا)
# ==============================================================================
WIFI_SSID = ''       # ضع اسم شبكتك هنا
WIFI_PASS = ''      # ضع كلمة المرور هنا
TB_SERVER = ''
TB_TOKEN  = ''       # الصق الـ Access Token هنا

# ==============================================================================
# 2. مكتبة MQTT (تم تصحيحها وفك الأسطر)
# ==============================================================================
class MQTTClient:
    def __init__(self, client_id, server, port=0, user=None, password=None, keepalive=0, ssl=False, ssl_params={}):
        if port == 0:
            port = 8883 if ssl else 1883
        self.client_id = client_id
        self.sock = None
        self.server = server
        self.port = port
        self.ssl = ssl
        self.ssl_params = ssl_params
        self.pid = 0
        self.cb = None
        self.user = user
        self.pswd = password
        self.keepalive = keepalive
        self.lw_topic = None
        self.lw_msg = None
        self.lw_qos = 0
        self.lw_retain = False

    def _send_str(self, s):
        self.sock.write(struct.pack("!H", len(s)))
        self.sock.write(s)

    def _recv_len(self):
        n = 0
        sh = 0
        while 1:
            b = self.sock.read(1)[0]
            n |= (b & 0x7f) << sh
            if not b & 0x80:
                return n
            sh += 7

    def connect(self, clean_session=True):
        self.sock = socket.socket()
        addr = socket.getaddrinfo(self.server, self.port)[0][-1]
        self.sock.connect(addr)
        if self.ssl:
            import ussl
            self.sock = ussl.wrap_socket(self.sock, **self.ssl_params)
        premsg = bytearray(b"\x10\0\0\0\0\0")
        msg = bytearray(b"\x04MQTT\x04\x02\0\0")
        sz = 10 + 2 + len(self.client_id)
        msg[6] = clean_session << 1
        if self.user:
            sz += 2 + len(self.user) + 2 + len(self.pswd)
            msg[6] |= 0xC0
        if self.keepalive:
            msg[7] |= self.keepalive >> 8
            msg[8] |= self.keepalive & 0x00FF
        i = 1
        while sz > 0x7f:
            premsg[i] = (sz & 0x7f) | 0x80
            sz >>= 7
            i += 1
        premsg[i] = sz
        self.sock.write(premsg, i + 2)
        self.sock.write(msg)
        self._send_str(self.client_id)
        if self.user:
            self._send_str(self.user)
            self._send_str(self.pswd)
        resp = self.sock.read(4)
        return resp[3]

    def publish(self, topic, msg, retain=False, qos=0):
        pkt = bytearray(b"\x30\0\0\0")
        pkt[0] |= qos << 1 | retain
        sz = 2 + len(topic) + len(msg)
        if qos > 0:
            sz += 2
        i = 1
        while sz > 0x7f:
            pkt[i] = (sz & 0x7f) | 0x80
            sz >>= 7
            i += 1
        pkt[i] = sz
        self.sock.write(pkt, i + 1)
        self._send_str(topic)
        self.sock.write(msg)

    def disconnect(self):
        self.sock.write(b"\xe0\0")
        self.sock.close()

# ==============================================================================
# 3. مكتبة الشاشة LCD (تم تصحيحها وفك الأسطر)
# ==============================================================================
class LcdApi:
    def __init__(self, num_lines, num_columns):
        self.num_lines = num_lines
        self.num_columns = num_columns
        self.cursor_x = 0
        self.cursor_y = 0
        self.implied_newline = False
        self.backlight = True

    def clear(self):
        self.hal_write_command(0x01)
        time.sleep_ms(2)

    def putstr(self, string):
        for char in string:
            if char == '\n':
                self.implied_newline = True
            if self.implied_newline:
                self.implied_newline = False
                self.cursor_x = 0
                self.cursor_y = (self.cursor_y + 1) % self.num_lines
                self.hal_write_command(0x80 | (self.cursor_y << 6))
            if char != '\n':
                self.hal_write_data(ord(char))
                self.cursor_x += 1
            if self.cursor_x >= self.num_columns:
                self.cursor_x = 0
                self.cursor_y = (self.cursor_y + 1) % self.num_lines
                self.hal_write_command(0x80 | (self.cursor_y << 6))

    def move_to(self, cursor_x, cursor_y):
        self.cursor_x = cursor_x
        self.cursor_y = cursor_y
        addr = cursor_x & 0x3f
        if cursor_y & 1:
            addr += 0x40
        if cursor_y & 2:
            addr += 0x14
        self.hal_write_command(0x80 | addr)

class I2cLcd(LcdApi):
    def __init__(self, i2c, i2c_addr, num_lines, num_columns):
        self.i2c = i2c
        self.i2c_addr = i2c_addr
        self.i2c.writeto(self.i2c_addr, bytes([0]))
        time.sleep_ms(20)
        self.hal_write_init_nibble(0x03)
        time.sleep_ms(5)
        self.hal_write_init_nibble(0x03)
        time.sleep_ms(1)
        self.hal_write_init_nibble(0x03)
        time.sleep_ms(1)
        self.hal_write_init_nibble(0x02)
        self.hal_write_command(0x28)
        self.hal_write_command(0x0C)
        self.hal_write_command(0x06)
        self.hal_write_command(0x01)
        time.sleep_ms(2)
        super().__init__(num_lines, num_columns)

    def hal_write_init_nibble(self, nibble):
        byte = ((nibble >> 0) & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | 0x04, byte]))

    def hal_write_command(self, cmd):
        byte = ((cmd >> 4) & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | 0x04 | 0x08, byte | 0x08]))
        byte = ((cmd) & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | 0x04 | 0x08, byte | 0x08]))

    def hal_write_data(self, data):
        byte = ((data >> 4) & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | 0x04 | 0x08 | 0x01, byte | 0x08 | 0x01]))
        byte = ((data) & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | 0x04 | 0x08 | 0x01, byte | 0x08 | 0x01]))

# ==============================================================================
# 4. تشغيل الهاردوير (Pins)
# ==============================================================================
led = Pin(15, Pin.OUT)
trigger = Pin(3, Pin.OUT)
echo = Pin(2, Pin.IN)
pir = Pin(16, Pin.IN)

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
lcd = None
try:
    lcd = I2cLcd(i2c, 0x27, 2, 16)
    lcd.clear()
except:
    try:
        lcd = I2cLcd(i2c, 0x3f, 2, 16)
        lcd.clear()
    except:
        pass

# ==============================================================================
# 5. الاتصال بالشبكة
# ==============================================================================
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASS)

print("Connecting to WiFi...")
while not wlan.isconnected():
    time.sleep(1)
print("WiFi Connected:", wlan.ifconfig()[0])

if lcd:
    lcd.putstr("WiFi OK")
    time.sleep(1)
    lcd.clear()

# ==============================================================================
# 6. الاتصال بـ ThingsBoard
# ==============================================================================
client = MQTTClient("PicoW_Device", TB_SERVER, user=TB_TOKEN, password="")

def connect_mqtt():
    try:
        client.connect()
        print("Connected to ThingsBoard!")
        if lcd:
            lcd.putstr("Cloud OK")
            time.sleep(1)
            lcd.clear()
    except Exception as e:
        print("Failed to connect to TB:", e)

connect_mqtt()

# دالة قياس المسافة
def get_distance():
    trigger.low()
    time.sleep_us(2)
    trigger.high()
    time.sleep_us(5)
    trigger.low()
    try:
        t0 = time.ticks_us()
        while echo.value() == 0:
            if time.ticks_diff(time.ticks_us(), t0) > 10000: return 999
        off = time.ticks_us()
        while echo.value() == 1:
            if time.ticks_diff(time.ticks_us(), off) > 10000: return 999
        on = time.ticks_us()
        return (on - off) * 0.0343 / 2
    except:
        return 999

# ==============================================================================
# 7. البرنامج الرئيسي (Main Loop)
# ==============================================================================
last_send = 0
DELAY = 2

while True:
    try:
        # قراءة الحساسات
        dist = int(get_distance())
        motion = pir.value()
        
        # المنطق
        if motion == 1:
            led.value(1)
            motion_msg = "ALARM!"
            sec_short = "ALARM"
        else:
            led.value(0)
            motion_msg = "Safe"
            sec_short = "Safe"
            
        if dist < 10:
            park_msg = "BUSY"
        else:
            park_msg = "FREE"

        # -----------------------------------------------
        # تحديث الشاشة (المسافة + الحالة)
        # -----------------------------------------------
        if lcd:
            # السطر الأول: عرض المسافة
            lcd.move_to(0,0)
            lcd.putstr("Dist: " + str(dist) + " cm     ")
            
            # السطر الثاني: عرض حالة الموقف والأمان
            lcd.move_to(0,1)
            lcd.putstr("P:" + park_msg + " S:" + sec_short + "  ")

        # -----------------------------------------------
        # إرسال البيانات للموقع
        # -----------------------------------------------
        if time.time() - last_send > DELAY:
            payload = json.dumps({
                "distance": dist,
                "park_status": park_msg,
                "motion_status": motion_msg,
                "led_state": motion
            })
            print("Sending:", payload)
            client.publish("v1/devices/me/telemetry", payload)
            last_send = time.time()

    except Exception as e:
        print("Error:", e)
        time.sleep(2)
        try:
            client.disconnect()
            connect_mqtt()
        except:
            pass