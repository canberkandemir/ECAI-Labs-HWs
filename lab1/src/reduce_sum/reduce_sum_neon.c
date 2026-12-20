#include "kernels.h"
#include <arm_neon.h>

float reduce_sum_neon(const float *x, size_t n)
{
    float32x4_t vector_sum = vdupq_n_f32(0.0f);
    size_t i = 0;

    // Process 4 elements per iteration
    for (; i + 4 <= n; i += 4) {
        float32x4_t values = vld1q_f32(x + i);
        vector_sum = vaddq_f32(vector_sum, values);
    }

    // Combine the 4 partial sums
    float sum = vaddvq_f32(vector_sum);

    // Handle remaining elements
    for (; i < n; ++i) {
        sum += x[i];
    }

    return sum;
}