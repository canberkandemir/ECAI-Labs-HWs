#include "kernels.h"
#include <arm_neon.h>

void gemv_neon(const float *a, const float *x, float *y, size_t m, size_t k) {
    for (size_t i = 0; i < m; ++i) {
        float32x4_t vector_sum = vdupq_n_f32(0.0f);
        size_t j = 0;

        for (; j + 4 <= k; j += 4) {
            float32x4_t va = vld1q_f32(a + i * k + j);
            float32x4_t vx = vld1q_f32(x + j);

            vector_sum = vmlaq_f32(vector_sum, va, vx);
        }

        float sum = vaddvq_f32(vector_sum);

        for (; j < k; ++j) {
            sum += a[i * k + j] * x[j];
        }

        y[i] = sum;
    }
}