# RapidCheck fixture (CPP-TEST-009, CPP-TEST-008). The property is that
# rotating a point by theta and then by -theta returns the point. fail
# rotates by +theta twice, so RapidCheck falsifies the property.
cmake_minimum_required(VERSION 3.25)
project(fx_rapidcheck VERSION 1.0.0 LANGUAGES CXX)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
# The reusables also pass PIRLRUC_WITH_TESTS=ON.
option(FX_BUILD_TESTS "Build the fx_rapidcheck tests" ${PROJECT_IS_TOP_LEVEL})

add_library(fx_rotate src/rotate.cpp)
target_include_directories(fx_rotate PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_compile_features(fx_rotate PUBLIC cxx_std_20)

if(FX_BUILD_TESTS OR PIRLRUC_WITH_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
