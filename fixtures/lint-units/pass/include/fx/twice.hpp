#ifndef FX_TWICE_HPP
#define FX_TWICE_HPP

namespace fx {

/// Doubles a value.
/// @tparam T An arithmetic type.
/// @param value The value to double.
/// @return Two times @p value.
template <typename T> [[nodiscard]] constexpr T twice(T value);

} // namespace fx

#include "fx/twice.tpp"

#endif // FX_TWICE_HPP
