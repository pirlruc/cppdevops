#include "fxabi/point.hpp"

#include <cstdlib>

namespace fxabi {

int manhattan_length(Point point) {
    return std::abs(point.x) + std::abs(point.y);
}

}  // namespace fxabi
