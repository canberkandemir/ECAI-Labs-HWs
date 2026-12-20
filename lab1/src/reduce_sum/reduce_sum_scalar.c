#include "kernels.h"

float reduce_sum_scalar(const float *x, size_t n)
{
    float sum = 0.0f;

    for (size_t i = 0; i < n; ++i) {
        sum += x[i];
    }

    return sum;
}