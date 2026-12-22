# abidiff fixture (CPP-API-011). base is the previous release. pass adds
# one exported function; fail adds a member to struct Point.
cmake_minimum_required(VERSION 3.25)
project(fx_abi VERSION 1.0.0 LANGUAGES CXX)

include(GNUInstallDirs)

# CPP-BUILD-040: project-scoped test switch, on only at the top level.
# The reusables also pass PIRLRUC_WITH_TESTS=ON.
option(FX_BUILD_TESTS "Build the fx_abi tests" ${PROJECT_IS_TOP_LEVEL})

add_library(fxabi SHARED src/point.cpp)
target_include_directories(fxabi PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
target_compile_features(fxabi PUBLIC cxx_std_20)
set_target_properties(fxabi PROPERTIES
  CXX_VISIBILITY_PRESET hidden
  VISIBILITY_INLINES_HIDDEN ON
  VERSION ${PROJECT_VERSION}
  SOVERSION 1)

install(TARGETS fxabi
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
  RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})

if(FX_BUILD_TESTS OR PIRLRUC_WITH_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()
