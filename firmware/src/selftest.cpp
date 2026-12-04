#include "selftest.h"

#include <Arduino.h>
#include <Wire.h>

#include "config.h"
#include "ui.h"

namespace {

enum { T_DISPLAY, T_ACCEL, T_MAG, T_GPS, T_LORA, T_BATTERY, T_USB, T_LEDS, T_MOTOR, T_BUTTON, T_COUNT };
const char *const NAMES[T_COUNT] = {"Display", "Accel", "Compass", "GPS", "LoRa",
                                    "Battery", "USB", "LEDs", "Motor", "Button"};
int8_t results[T_COUNT];   // SELFTEST_* from ui.h
char details[T_COUNT][16];

void show(const char *footer) { uiSelfTest(NAMES, results, details, T_COUNT, footer); }

void set(int i, int8_t r, const char *fmt = "", float v = 0) {
  results[i] = r;
  snprintf(details[i], sizeof(details[i]), fmt, v);
  Serial.printf("selftest %-8s %s %s\n", NAMES[i],
                r == SELFTEST_PASS ? "PASS" : r == SELFTEST_FAIL ? "FAIL" : r == SELFTEST_LOOK ? "LOOK" : "-",
                details[i]);
  show(nullptr);
}

// WHO_AM_I: LIS3DH 0x0F -> 0x33, LIS2MDL 0x4F -> 0x40.
bool whoAmI(uint8_t addr, uint8_t reg, uint8_t want) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(addr, (uint8_t)1) != 1) return false;
  return Wire.read() == want;
}

// Any NMEA sentence start from the GPS within the timeout (it talks at 1 Hz from power-up).
bool gpsTalks(uint32_t timeoutMs) {
  uint32_t t0 = millis();
  char prev = 0;
  while (millis() - t0 < timeoutMs) {
    while (Serial1.available()) {
      char c = Serial1.read();
      if (prev == '$' && c == 'G') return true;
      prev = c;
    }
    delay(5);
  }
  return false;
}

}  // namespace

bool selfTestRun(Adafruit_NeoPixel &leds, bool radioOk) {
  for (int i = 0; i < T_COUNT; i++) results[i] = SELFTEST_PENDING, details[i][0] = 0;
  Serial.println("selftest: start");
  show("Testing...");

  set(T_DISPLAY, SELFTEST_LOOK, "read this?");
  set(T_ACCEL, whoAmI(0x18, 0x0F, 0x33) ? SELFTEST_PASS : SELFTEST_FAIL, "LIS3DH 0x18");
  set(T_MAG, whoAmI(0x1E, 0x4F, 0x40) ? SELFTEST_PASS : SELFTEST_FAIL, "LIS2MDL 0x1E");
  set(T_GPS, gpsTalks(3000) ? SELFTEST_PASS : SELFTEST_FAIL, "NMEA %.0f baud", GPS_BAUD);
  set(T_LORA, radioOk ? SELFTEST_PASS : SELFTEST_FAIL, "SX1276");   // RadioLib checks the version register

  float v = analogReadMilliVolts(PIN_BATTERY) * BATTERY_DIVIDER / 1000.0f;
  set(T_BATTERY, v > 3.0f && v < 4.35f ? SELFTEST_PASS : SELFTEST_FAIL, "%.2f V", v);
  bool usb = digitalRead(PIN_VBUS_SENSE);
  bool full = digitalRead(PIN_CHG_SENSE);
  set(T_USB, SELFTEST_LOOK, usb ? (full ? "in, cell full" : "in, charging") : "unplugged");

  // LEDs: red, green, blue, white along the chain, then all off.
  const uint32_t colours[] = {0x400000, 0x004000, 0x000040, 0x303030};
  for (uint32_t c : colours) {
    for (int k = 0; k < LED_COUNT; k++) {
      leds.clear();
      leds.setPixelColor(k, c);
      leds.show();
      delay(120);
    }
  }
  leds.fill(0x303030);
  leds.show();
  delay(400);
  leds.clear();
  leds.show();
  set(T_LEDS, SELFTEST_LOOK, "4 x R, G, B, W");

  for (int k = 0; k < 3; k++) {
    digitalWrite(PIN_MOTOR, HIGH);
    delay(150);
    digitalWrite(PIN_MOTOR, LOW);
    delay(200);
  }
  set(T_MOTOR, SELFTEST_LOOK, "3 buzzes");

  show("Press the button");
  uint32_t t0 = millis();
  bool pressed = false;
  while (digitalRead(PIN_BUTTON) == LOW && millis() - t0 < 3000) delay(10);   // let go first
  t0 = millis();
  while (!pressed && millis() - t0 < 10000) {
    pressed = digitalRead(PIN_BUTTON) == LOW;
    delay(10);
  }
  set(T_BUTTON, pressed ? SELFTEST_PASS : SELFTEST_FAIL, pressed ? "pressed" : "none in 10 s");

  bool ok = true;
  for (int i = 0; i < T_COUNT; i++) ok = ok && results[i] != SELFTEST_FAIL;
  Serial.printf("selftest: %s\n", ok ? "PASS" : "FAIL");
  show(ok ? "PASS - press to go on" : "FAIL - press to go on");
  while (digitalRead(PIN_BUTTON) == LOW) delay(10);
  t0 = millis();
  while (digitalRead(PIN_BUTTON) == HIGH && millis() - t0 < 60000) delay(10);
  while (digitalRead(PIN_BUTTON) == LOW) delay(10);
  return ok;
}
