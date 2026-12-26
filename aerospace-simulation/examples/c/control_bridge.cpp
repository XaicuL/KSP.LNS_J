#include <chrono>
#include <thread>
#include <krpc.hpp>
#include <krpc/services/space_center.hpp>

extern "C" int aerosim_safe_throttle_test(float *observed, float *restored) {
  try {
    auto conn = krpc::connect("Aerosim native control test");
    krpc::services::SpaceCenter sc(&conn);
    auto vessel = sc.active_vessel();
    auto ctl = vessel.control();
    if (vessel.situation() != krpc::services::SpaceCenter::VesselSituation::pre_launch || ctl.throttle() != 0) return 3;
    for (auto engine : vessel.parts().engines()) if (engine.active() || engine.thrust() > 0) return 4;
    try {
      ctl.set_throttle(0.1f);
      std::this_thread::sleep_for(std::chrono::milliseconds(400));
      *observed = ctl.throttle();
      ctl.set_throttle(0.0f);
      std::this_thread::sleep_for(std::chrono::milliseconds(400));
      *restored = ctl.throttle();
    } catch (...) { ctl.set_throttle(0.0f); throw; }
    return 0;
  } catch (...) { return 2; }
}
