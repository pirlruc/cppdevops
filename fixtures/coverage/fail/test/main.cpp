// Module b never runs: the total stays over the threshold, module b does not.
int fx_a(int sum);

int main() { return fx_a(0) == 0 ? 1 : 0; }
