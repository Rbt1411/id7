#ifndef ES_TEST_TONE_H
#define ES_TEST_TONE_H
#include <math.h>
#include <stdint.h>
/* Three 100 ms beeps, first at 0.20 s, 0.45 s apart. Remaining time is silence
 * for the device diagnostics and to let the final frames reach the speakers. */
#define ES_TONE_SECONDS 2.25
static inline int16_t es_test_tone(double t) {
    const double start = 0.20, interval = 0.45, length = 0.10, ramp = 0.012;
    double x = t - start;
    if (x < 0 || x >= 3 * interval) return 0;
    double p = fmod(x, interval);
    if (p >= length) return 0;
    double env = fmin(1.0, p / ramp) * fmin(1.0, (length - p) / ramp);
    return (int16_t)(32767.0 * .12 * env * sin(6.283185307179586 * 880.0 * t));
}
#endif
