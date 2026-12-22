# lint-modules fixture (CPPD-MODLINT-001). The sources are in modules/fx and
# include/fx is a link into it. pass is clean; fail has a clang-tidy finding
# in modules/fx/src/sum.cpp, which no check read while the lint folders were
# only include/ and src/.
cmake_minimum_required(VERSION 3.25)
project(fx_lint_modules VERSION 1.0.0 LANGUAGES CXX)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
# The reusables also pass PIRLRUC_WITH_TESTS=ON.
option(FX_BUILD_TESTS "Build the fx_lint_modules tests" ${PROJECT_IS_TOP_LEVEL})

add_library(fx_sum modules/fx/src/sum.cpp)
target_include_directories(fx_sum PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/modules/fx/include)
target_compile_features(fx_sum PUBLIC cxx_std_20)

if(FX_BUILD_TESTS OR PIRLRUC_WITH_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
