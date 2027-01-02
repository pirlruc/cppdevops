#include <benchmark/benchmark.h>

#include <cstddef>
#include <vector>

#include "fx/blur.hpp"

namespace {

constexpr std::size_t kSide = 256;

// The modeled time of one blur pass: 2^-15 s, about the measured time. The
// timed loop runs the real blur, but each iteration reports this time per
// pass (manual time) instead of the clock, so the median is the same on every
// machine and every run: pass matches its record exactly and fail, with four
// passes, moves +300%. A measured fixture would test runner noise, not the
// gate (CI-067). A binary fraction keeps the sums of it exact.
constexpr double kSecondsPerPass = 1.0 / 32768.0;

void BM_BoxBlur(benchmark::State& state) {
    std::vector<float> image(kSide * kSide);
    for (std::size_t i = 0; i < image.size(); ++i) {
        image[i] = static_cast<float>(i % 251);
    }
    const double seconds = kSecondsPerPass * fx::box_blur_passes();
    for (auto _ : state) {
        benchmark::DoNotOptimize(fx::box_blur(image, kSide, kSide));
        state.SetIterationTime(seconds);
    }
}

}  // namespace

BENCHMARK(BM_BoxBlur)->UseManualTime();
