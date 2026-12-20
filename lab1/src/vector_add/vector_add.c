#include "kernels.h"

void vector_add_scalar(const float *a, const float *b, float *y, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        y[i] = a[i] + b[i];
    }
}

