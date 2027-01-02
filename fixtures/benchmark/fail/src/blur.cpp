#include "fx/blur.hpp"

#include <cstddef>
#include <vector>

namespace fx {

namespace {

std::vector<float> blur_once(const std::vector<float>& image, std::size_t width,
                             std::size_t height) {
    std::vector<float> out(image);
    for (std::size_t y = 1; y + 1 < height; ++y) {
        for (std::size_t x = 1; x + 1 < width; ++x) {
            float sum = 0.0F;
            for (std::size_t dy = 0; dy < 3; ++dy) {
                for (std::size_t dx = 0; dx < 3; ++dx) {
                    sum += image[(y + dy - 1) * width + (x + dx - 1)];
                }
            }
            out[y * width + x] = sum / 9.0F;
        }
    }
    return out;
}

// The regression: four passes of the blur where the record has one.
constexpr int kPasses = 4;

}  // namespace

std::vector<float> box_blur(const std::vector<float>& image, std::size_t width,
                            std::size_t height) {
    std::vector<float> out = blur_once(image, width, height);
    for (int pass = 1; pass < kPasses; ++pass) {
        out = blur_once(out, width, height);
    }
    return out;
}

int box_blur_passes() noexcept { return kPasses; }

}  // namespace fx
