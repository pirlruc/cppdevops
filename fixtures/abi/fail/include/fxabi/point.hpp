#ifndef FXABI_POINT_HPP
#define FXABI_POINT_HPP

/// Marks a symbol as part of the exported ABI.
#define FXABI_API __attribute__((visibility("default")))

namespace fxabi {

/// A point on an integer grid.
struct Point {
    int x;  ///< Horizontal coordinate.
    int y;  ///< Vertical coordinate.
    int z;  ///< Depth coordinate.
};

/// Returns the Manhattan length of a point.
/// @param point The point to measure.
/// @return The sum of the absolute coordinates.
[[nodiscard]] FXABI_API int manhattan_length(Point point);

}  // namespace fxabi

#endif  // FXABI_POINT_HPP
