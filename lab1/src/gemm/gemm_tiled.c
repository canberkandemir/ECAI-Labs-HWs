#include "kernels.h"

void gemm_tiled(const float *a, const float *b, float *c,
                size_t m, size_t n, size_t k, size_t tile)
{
    // Initialize output matrix to zero
    for (size_t i = 0; i < m * n; ++i) {
        c[i] = 0.0f;
    }

    // Iterate over tiles
    for (size_t ii = 0; ii < m; ii += tile) {
        for (size_t jj = 0; jj < n; jj += tile) {
            for (size_t qq = 0; qq < k; qq += tile) {

                size_t i_end = (ii + tile < m) ? ii + tile : m;
                size_t j_end = (jj + tile < n) ? jj + tile : n;
                size_t q_end = (qq + tile < k) ? qq + tile : k;

                // Compute within each tile
                for (size_t i = ii; i < i_end; ++i) {
                    for (size_t j = jj; j < j_end; ++j) {
                        for (size_t q = qq; q < q_end; ++q) {
                            c[i * n + j] +=
                                a[i * k + q] * b[q * n + j];
                        }
                    }
                }
            }
        }
    }
}