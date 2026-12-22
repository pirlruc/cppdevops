# lint-units fixture (CPP-LINT-002). include/fx/twice.tpp is a template body that
# twice.hpp includes. pass lets clang-tidy report on it; fail filters it out.
cmake_minimum_required(VERSION 3.25)
project(fx_lint_units VERSION 1.0.0 LANGUAGES CXX)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
# The reusables also pass PIRLRUC_WITH_TESTS=ON.
option(FX_BUILD_TESTS "Build the fx_lint_units tests" ${PROJECT_IS_TOP_LEVEL})

add_library(fx_sum src/sum.cpp)
target_include_directories(fx_sum PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_compile_features(fx_sum PUBLIC cxx_std_20)

if(FX_BUILD_TESTS OR PIRLRUC_WITH_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
