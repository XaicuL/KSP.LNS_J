#include <iostream>
extern "C" int aerosim_safe_throttle_test(float*, float*);
int main() {
  float value = -1, restored = -1;
  auto result = aerosim_safe_throttle_test(&value, &restored);
  if (result) { std::cerr << "Control test failed or precondition not met: " << result << '\n'; return result; }
  std::cout << "C++ throttle observed=" << value << " restored=" << restored << '\n';
  return value > 0.09f && value < 0.11f && restored == 0 ? 0 : 1;
}
