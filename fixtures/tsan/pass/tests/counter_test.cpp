// Two threads add to one counter. The exit code is 0 when the final
// count is the sum of both threads' increments.
#include <atomic>
#include <thread>

namespace {

constexpr int kIterations = 10000;

}  // namespace

int main() {
    std::atomic<int> counter{0};
    auto work = [&counter] {
        for (int i = 0; i < kIterations; ++i) {
            counter.fetch_add(1, std::memory_order_relaxed);
        }
    };
    std::thread first(work);
    std::thread second(work);
    first.join();
    second.join();
    return counter.load() == 2 * kIterations ? 0 : 1;
}
