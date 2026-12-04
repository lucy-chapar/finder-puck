#pragma once
#include <Adafruit_NeoPixel.h>
// Bench self-test for a bare board with its panel, before it goes into a case.
// Runs on the first boot after flashing, when the button is held through the
// start-up screen, or on the serial command 't'.  Each line shows PASS, FAIL or
// LOOK (check by eye or feel).  The result also goes to the serial port.
// Returns true when every automatic check passed.
bool selfTestRun(Adafruit_NeoPixel &leds, bool radioOk);
