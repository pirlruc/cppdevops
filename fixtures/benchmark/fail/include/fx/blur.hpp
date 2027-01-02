#ifndef FX_BLUR_HPP
#define FX_BLUR_HPP

#include <cstddef>
#include <vector>

namespace fx {

/// Blurs a row-major image with a 3x3 box filter; the border is copied.
/// @param image The pixels, width * height of them.
/// @param width The number of columns.
/// @param height The number of rows.
/// @return The blurred pixels.
[[nodiscard]] std::vector<float> box_blur(const std::vector<float>& image, std::size_t width,
                                          std::size_t height);

/// Counts the 3x3 box filter passes that box_blur makes over the image.
/// @return The number of passes.
[[nodiscard]] int box_blur_passes() noexcept;

}  // namespace fx

#endif  // FX_BLUR_HPP
