add_executable(fx_abi_test point_test.cpp)
target_link_libraries(fx_abi_test PRIVATE fxabi)

add_test(NAME fx_abi_test COMMAND fx_abi_test)
