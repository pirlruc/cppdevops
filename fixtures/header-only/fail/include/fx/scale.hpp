#ifndef FX_SCALE_HPP
#define FX_SCALE_HPP

namespace fx {

/// Multiplies a value by seven.
/// @param value The value to multiply.
/// @return Seven times @p value.
[[nodiscard]] constexpr int seven_times(int value) { return value * 7; }

} // namespace fx

#endif // FX_SCALE_HPP
