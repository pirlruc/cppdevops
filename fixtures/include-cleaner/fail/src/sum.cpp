#include "fx/sum.hpp"

#include <numeric>
#include <span>
#include <vector>

namespace fx {

int sum(std::span<const int> values) {
    return std::accumulate(values.begin(), values.end(), 0);
}

} // namespace fx
