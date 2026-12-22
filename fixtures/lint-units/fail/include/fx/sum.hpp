#ifndef FX_SUM_HPP
#define FX_SUM_HPP

#include <span>

namespace fx {

/// Adds the values.
/// @param values The values to add.
/// @return The sum, or zero when @p values is empty.
[[nodiscard]] int sum(std::span<const int> values);

} // namespace fx

#endif // FX_SUM_HPP
