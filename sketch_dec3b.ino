#include <DHT.h>

// ================= PIN SENSOR =================
#define TRIG_PIN 2
#define ECHO_PIN 3
#define WATER_PIN A0
#define DHT_PIN 7
#define DHT_TYPE DHT11

// ================= PIN OUTPUT =================
#define BUZZER 5
#define LED_MERAH 6
#define LED_KUNING 9
#define LED_HIJAU 10

DHT dht(DHT_PIN, DHT_TYPE);

// ================= BATAS SENSOR =================
const int BATAS_SIAGA_NAIK = 250;
const int BATAS_SIAGA_TURUN = 230;

const int BATAS_BAHAYA_NAIK = 500;
const int BATAS_BAHAYA_TURUN = 480;

// ================= WAKTU =================
const unsigned long INTERVAL = 5000;
unsigned long waktuSebelumnya = 0;

// ================= STATUS =================
String status = "AMAN";

// ================= RATA-RATA SENSOR =================
int bacaSensorAir() {
  long total = 0;

  for (int i = 0; i < 10; i++) {
    total += analogRead(WATER_PIN);
    delay(10);
  }

  return total / 10;
}

void setup() {
  Serial.begin(9600);

  dht.begin();

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(WATER_PIN, INPUT);

  pinMode(BUZZER, OUTPUT);
  pinMode(LED_MERAH, OUTPUT);
  pinMode(LED_KUNING, OUTPUT);
  pinMode(LED_HIJAU, OUTPUT);

  digitalWrite(BUZZER, HIGH);

  Serial.println("Sistem Peringatan Dini Banjir");
  Serial.println("Arduino siap.");
}

void loop() {

  if (millis() - waktuSebelumnya < INTERVAL) {
    return;
  }

  waktuSebelumnya = millis();

  // BACA SENSOR AIR
  int nilaiAir = bacaSensorAir();

  // BACA DHT11
  float suhu = dht.readTemperature();
  float kelembapan = dht.readHumidity();

  // BACA HC-SR04
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);

  digitalWrite(TRIG_PIN, LOW);

  long durasi = pulseIn(ECHO_PIN, HIGH, 30000);

  float jarak = -1;

  if (durasi > 0) {
    jarak = durasi * 0.0343 / 2;
  }

  // ================= STATUS BANJIR =================

  if (status == "AMAN") {

    if (nilaiAir >= BATAS_BAHAYA_NAIK) {
      status = "BAHAYA BANJIR";
    }
    else if (nilaiAir >= BATAS_SIAGA_NAIK) {
      status = "SIAGA";
    }

  }

  else if (status == "SIAGA") {

    if (nilaiAir >= BATAS_BAHAYA_NAIK) {
      status = "BAHAYA BANJIR";
    }
    else if (nilaiAir < BATAS_SIAGA_TURUN) {
      status = "AMAN";
    }

  }

  else if (status == "BAHAYA BANJIR") {

    if (nilaiAir < BATAS_BAHAYA_TURUN) {

      if (nilaiAir >= BATAS_SIAGA_TURUN) {
        status = "SIAGA";
      }
      else {
        status = "AMAN";
      }

    }

  }

  // ================= LED DAN BUZZER =================

  digitalWrite(LED_MERAH, LOW);
  digitalWrite(LED_KUNING, LOW);
  digitalWrite(LED_HIJAU, LOW);

  if (status == "BAHAYA BANJIR") {

    digitalWrite(LED_MERAH, HIGH);
    digitalWrite(BUZZER, LOW);

  }

  else if (status == "SIAGA") {

    digitalWrite(LED_KUNING, HIGH);
    digitalWrite(BUZZER, HIGH);

  }

  else {

    digitalWrite(LED_HIJAU, HIGH);
    digitalWrite(BUZZER, HIGH);

  }

  // ================= KIRIM DATA SERIAL =================

  Serial.print(nilaiAir);
  Serial.print(",");

  Serial.print(isnan(suhu) ? -1 : suhu, 2);
  Serial.print(",");

  Serial.print(isnan(kelembapan) ? -1 : kelembapan, 2);
  Serial.print(",");

  Serial.print(jarak, 2);
  Serial.print(",");

  Serial.println(status);

}