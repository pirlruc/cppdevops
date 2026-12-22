find_package(rapidcheck CONFIG REQUIRED)

add_executable(fx_rotate_property rotate_property.cpp)
target_link_libraries(fx_rotate_property PRIVATE fx_rotate rapidcheck)

add_test(NAME fx_rotate_property COMMAND fx_rotate_property)
# CPP-TEST-008: a fixed seed, not the clock.
set_tests_properties(fx_rotate_property PROPERTIES
  LABELS property
  ENVIRONMENT "RC_PARAMS=seed=20261222")
