#include <benchmark/benchmark.h>

#include <cstddef>
#include <vector>

#include "fx/blur.hpp"

namespace {

constexpr std::size_t kSide = 256;

void BM_BoxBlur(benchmark::State& state) {
    std::vector<float> image(kSide * kSide);
    for (std::size_t i = 0; i < image.size(); ++i) {
        image[i] = static_cast<float>(i % 251);
    }
    for (auto _ : state) {
        benchmark::DoNotOptimize(fx::box_blur(image, kSide, kSide));
    }
}

}  // namespace

BENCHMARK(BM_BoxBlur);
