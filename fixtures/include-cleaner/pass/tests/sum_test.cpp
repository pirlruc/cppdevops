// Exit code 0 when fx::sum adds three known values.
#include <array>

#include "fx/sum.hpp"

int main() {
    constexpr std::array<int, 3> values{1, 2, 3};
    return fx::sum(values) == 6 ? 0 : 1;
}
