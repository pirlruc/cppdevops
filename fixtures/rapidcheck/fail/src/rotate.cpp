#include "fx/rotate.hpp"

#include <cmath>

namespace fx {

Point2 rotate(Point2 point, double theta) {
    const double cos_theta = std::cos(theta);
    const double sin_theta = std::sin(theta);
    return Point2{(cos_theta * point.x) - (sin_theta * point.y), (sin_theta * point.x) + (cos_theta * point.y)};
}

}  // namespace fx
