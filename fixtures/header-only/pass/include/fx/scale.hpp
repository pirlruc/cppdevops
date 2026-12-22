#ifndef FX_SCALE_HPP
#define FX_SCALE_HPP

namespace fx {

/// Doubles a value.
/// @param value The value to double.
/// @return Two times @p value.
[[nodiscard]] constexpr int twice(int value) { return value + value; }

} // namespace fx

#endif // FX_SCALE_HPP
