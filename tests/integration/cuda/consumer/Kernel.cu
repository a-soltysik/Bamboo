#include "Kernel.cuh"
#include <cuda_runtime.h>

__global__ void bamboo_kernel() {}

void launch_kernel() {
    bamboo_kernel<<<1, 1>>>();
}
