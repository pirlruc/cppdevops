# Google Benchmark fixture (CPP-PERF-004). The benchmark runs a box blur and
# reports a modeled time per blur pass (manual time), so its median does not
# depend on the machine. fail blurs four times where pass blurs once, under
# the same benchmark name, so its median moves +300% from the record of pass.
cmake_minimum_required(VERSION 3.25)
project(fx_benchmark VERSION 1.0.0 LANGUAGES CXX)

# A project-scoped switch, like the tests one (CPP-BUILD-040). The reusable
# also passes PIRLRUC_WITH_BENCHMARKS=ON and the benchmark_option input.
option(FX_BUILD_BENCHMARKS "Build the fx_benchmark benchmarks" ${PROJECT_IS_TOP_LEVEL})

add_library(fx_blur src/blur.cpp)
target_include_directories(fx_blur PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_compile_features(fx_blur PUBLIC cxx_std_20)

if(FX_BUILD_BENCHMARKS OR PIRLRUC_WITH_BENCHMARKS)
  find_package(benchmark CONFIG REQUIRED)
  add_executable(fx_blur_bench bench/blur_bench.cpp)
  target_link_libraries(fx_blur_bench PRIVATE fx_blur benchmark::benchmark benchmark::benchmark_main)
endif()
