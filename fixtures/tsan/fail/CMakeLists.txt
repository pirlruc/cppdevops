# TSan fixture (CPP-DYN-004). pass counts with std::atomic<int>; fail
# counts with a plain int, which is a data race TSan must report.
cmake_minimum_required(VERSION 3.25)
project(fx_tsan VERSION 1.0.0 LANGUAGES CXX)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
# The reusables also pass PIRLRUC_WITH_TESTS=ON.
option(FX_BUILD_TESTS "Build the fx_tsan tests" ${PROJECT_IS_TOP_LEVEL})

if(FX_BUILD_TESTS OR PIRLRUC_WITH_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
