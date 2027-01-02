// Both modules run.
int fx_a(int sum);
int fx_b(int x);

int main() { return fx_a(0) + fx_b(0) == 0 ? 1 : 0; }
