#include "fxabi/point.hpp"

#include <algorithm>
#include <cstdlib>

namespace fxabi {

int manhattan_length(Point point) {
    return std::abs(point.x) + std::abs(point.y);
}

int chebyshev_length(Point point) {
    return std::max(std::abs(point.x), std::abs(point.y));
}

}  // namespace fxabi
