add_executable(fx_sum_test sum_test.cpp)
target_link_libraries(fx_sum_test PRIVATE fx_sum)

add_test(NAME fx_sum_test COMMAND fx_sum_test)
