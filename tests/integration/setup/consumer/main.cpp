#include <iostream>

#ifdef BAMBOO_SETUP_CUDA
void setup_launch();
#endif

int main() {
#ifdef BAMBOO_SETUP_CUDA
    setup_launch();
#endif
    std::cout << "setup-ok\n";
}
