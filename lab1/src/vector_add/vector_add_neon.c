#include "kernels.h"
#include <arm_neon.h>

void vector_add_neon(const float *a, const float *b, float *y, size_t n) {
    size_t i = 0;

    for (; i + 4 <= n; i += 4) {
        float32x4_t va = vld1q_f32(a + i);
        float32x4_t vb = vld1q_f32(b + i);
        float32x4_t sum = vaddq_f32(va, vb);
        vst1q_f32(y + i, sum);
    }

    for (; i < n; ++i) {
        y[i] = a[i] + b[i];
    }
}