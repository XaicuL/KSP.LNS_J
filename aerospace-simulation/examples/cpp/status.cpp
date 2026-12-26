#include <exception>
#include <iostream>
#include <krpc.hpp>
#include <krpc/services/krpc.hpp>

int main() {
  try {
    auto conn = krpc::connect("Aerosim C++ status");
    krpc::services::KRPC service(&conn);
    std::cout << "kRPC " << service.get_status().version() << '\n';
    return 0;
  } catch (const std::exception& e) {
    std::cerr << "Connection failed: " << e.what() << '\n';
    return 1;
  }
}
