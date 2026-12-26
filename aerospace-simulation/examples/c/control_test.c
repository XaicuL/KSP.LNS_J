#include <stdio.h>
int aerosim_safe_throttle_test(float *observed, float *restored);
int main(void) {
    float value = -1, restored = -1;
    int result = aerosim_safe_throttle_test(&value, &restored);
    if (result) { fprintf(stderr, "Control test failed or precondition not met: %d\n", result); return result; }
    printf("C throttle observed=%.3f restored=%.3f\n", value, restored);
    return (value > 0.09f && value < 0.11f && restored == 0) ? 0 : 1;
}
