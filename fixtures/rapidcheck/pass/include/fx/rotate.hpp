#ifndef FX_ROTATE_HPP
#define FX_ROTATE_HPP

namespace fx {

/// A point in the plane.
struct Point2 {
    double x;  ///< Horizontal coordinate.
    double y;  ///< Vertical coordinate.
};

/// Rotates a point about the origin.
/// @param point The point to rotate.
/// @param theta The angle in radians, counterclockwise.
/// @return The rotated point.
[[nodiscard]] Point2 rotate(Point2 point, double theta);

}  // namespace fx

#endif  // FX_ROTATE_HPP
