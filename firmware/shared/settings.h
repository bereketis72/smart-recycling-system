#pragma once
#include <stdint.h>
// Draft pin assignment for ESP-WROOM-32; compare printed board pins before wiring.
constexpr int TRIG[6]={13,14,18,19,21,22};
constexpr int ECHO[6]={34,35,36,39,32,33};
constexpr int UART_RX=16, UART_TX=17;
// Set true only after actual per-bin sensor calibration; physical sorting remains disabled.
constexpr bool CALIBRATION_CONFIRMED=false;
constexpr float BIN_EMPTY_CM[5]={30,30,30,30,30};
constexpr float BIN_FULL_CM[5]={5,5,5,5,5};
constexpr float ENTRY_PRESENT_CM=12, ENTRY_CLEAR_CM=18;
constexpr uint32_t UART_BAUD=115200;
