__device__ int setup_device_value();

__global__ void setup_kernel(int* value) {
    *value = setup_device_value();
}

void setup_launch() {
    setup_kernel<<<1, 1>>>(nullptr);
}
