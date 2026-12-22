// Exit code 0 when the Manhattan length of (3, -4) is 7.
#include "fxabi/point.hpp"

int main() {
    return fxabi::manhattan_length(fxabi::Point{3, -4}) == 7 ? 0 : 1;
}
