// Property: rotating a point by theta and then by -theta returns the
// point within kTolerance. RC_PARAMS from ctest fixes the seed.
#include <rapidcheck.h>

#include <cmath>

#include "fx/rotate.hpp"

namespace {

constexpr double kTolerance = 1e-9;
constexpr int kMilli = 1000;

/// Draws a value in [-limit, limit] with a step of 1/kMilli.
double draw(int limit) {
    return static_cast<double>(*rc::gen::inRange(-limit * kMilli, (limit * kMilli) + 1)) / kMilli;
}

}  // namespace

int main() {
    const bool passed = rc::check("rotate by theta, then by -theta, is the identity", [] {
        const fx::Point2 point{draw(1000), draw(1000)};
        const double theta = draw(7);
        const fx::Point2 back = fx::rotate(fx::rotate(point, theta), -theta);
        RC_ASSERT(std::abs(back.x - point.x) <= kTolerance);
        RC_ASSERT(std::abs(back.y - point.y) <= kTolerance);
    });
    return passed ? 0 : 1;
}
