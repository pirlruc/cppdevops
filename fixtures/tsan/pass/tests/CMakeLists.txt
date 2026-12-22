find_package(Threads REQUIRED)

add_executable(fx_tsan_counter counter_test.cpp)
target_compile_features(fx_tsan_counter PRIVATE cxx_std_20)
target_link_libraries(fx_tsan_counter PRIVATE Threads::Threads)

add_test(NAME fx_tsan_counter COMMAND fx_tsan_counter)
