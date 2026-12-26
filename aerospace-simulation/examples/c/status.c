#include <stdio.h>
int aerosim_krpc_version(char *out, unsigned long size);
int main(void) {
    char version[128];
    int result = aerosim_krpc_version(version, sizeof version);
    if (result) { fprintf(stderr, "kRPC connection failed (%d)\n", result); return result; }
    printf("kRPC %s\n", version);
    return 0;
}
