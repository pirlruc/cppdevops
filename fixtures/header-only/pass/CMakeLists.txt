# header-only fixture (CPPD-HDRTIDY-001). An INTERFACE library has no
# translation unit, so the configure writes no compile command for it.
cmake_minimum_required(VERSION 3.25)
project(fx_header_only VERSION 1.0.0 LANGUAGES CXX)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
option(FX_BUILD_TESTS "Build the fx_header_only tests" ${PROJECT_IS_TOP_LEVEL})

add_library(fx_scale INTERFACE)
target_include_directories(fx_scale INTERFACE
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>)
target_compile_features(fx_scale INTERFACE cxx_std_20)
