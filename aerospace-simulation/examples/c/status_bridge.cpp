#include <algorithm>
#include <cstring>
#include <exception>
#include <krpc.hpp>
#include <krpc/services/krpc.hpp>

extern "C" int aerosim_krpc_version(char *out, unsigned long size) {
    if (!out || !size) return 1;
    try {
        auto conn = krpc::connect("Aerosim C status");
        krpc::services::KRPC service(&conn);
        const auto version = service.get_status().version();
        const auto n = std::min(version.size(), static_cast<size_t>(size - 1));
        std::memcpy(out, version.data(), n);
        out[n] = '\0';
        return 0;
    } catch (const std::exception&) {
        out[0] = '\0';
        return 2;
    }
}
