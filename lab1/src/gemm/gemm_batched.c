#include "kernels.h"

void gemm_batched_scalar(const float *a, const float *b, float *c,
                         size_t batch, size_t m, size_t n, size_t k)
{
    for (size_t t = 0; t < batch; ++t) {
        for (size_t i = 0; i < m; ++i) {
            for (size_t j = 0; j < n; ++j) {

                float sum = 0.0f;

                for (size_t q = 0; q < k; ++q) {
                    sum += a[(t * m + i) * k + q] *
                           b[q * n + j];
                }

                c[(t * m + i) * n + j] = sum;
            }
        }
    }
}

void gemm_batched_tiled(const float *a, const float *b, float *c,
                        size_t batch, size_t m, size_t n,
                        size_t k, size_t tile)
{
    for (size_t t = 0; t < batch; ++t) {
        gemm_tiled(
            a + t * m * k,
            b,
            c + t * m * n,
            m, n, k, tile
        );
    }
}

void gemm_batched_omp_batch(const float *a, const float *b, float *c,
                            size_t batch, size_t m, size_t n,
                            size_t k, size_t tile)
{
    #pragma omp parallel for
    for (size_t t = 0; t < batch; ++t) {
        gemm_tiled(
            a + t * m * k,
            b,
            c + t * m * n,
            m, n, k, tile
        );
    }
}

void gemm_batched_omp_tiles(const float *a, const float *b, float *c,
                            size_t batch, size_t m, size_t n,
                            size_t k, size_t tile)
{
    if (tile == 0) return;

    #pragma omp parallel for collapse(3)
    for (size_t t = 0; t < batch; ++t) {
        for (size_t ii = 0; ii < m; ii += tile) {
            for (size_t jj = 0; jj < n; jj += tile) {

                size_t i_end = (ii + tile < m) ? ii + tile : m;
                size_t j_end = (jj + tile < n) ? jj + tile : n;

                for (size_t i = ii; i < i_end; ++i) {
                    for (size_t j = jj; j < j_end; ++j) {

                        float sum = 0.0f;

                        for (size_t q = 0; q < k; ++q) {
                            sum += a[(t * m + i) * k + q] *
                                   b[q * n + j];
                        }

                        c[(t * m + i) * n + j] = sum;
                    }
                }
            }
        }
    }
}
