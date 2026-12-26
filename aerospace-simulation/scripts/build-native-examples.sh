#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CXXFLAGS="-std=c++17 -DASIO_STANDALONE"
clang++ $CXXFLAGS -I"$ROOT/vendor/asio-1.24.0" -I"$ROOT/vendor/protobuf-3.19.6/include" -I"$ROOT/vendor/krpc-cpp-0.5.4/include" "$ROOT/examples/cpp/status.cpp" -L"$ROOT/vendor/krpc-cpp-0.5.4/lib" -lkrpc "$ROOT/vendor/protobuf-3.19.6/lib/libprotobuf.a" -lz -Wl,-headerpad_max_install_names -o "$ROOT/examples/cpp/status"
install_name_tool -change lib/libkrpc.0.5.4.dylib @rpath/libkrpc.0.5.4.dylib -add_rpath '@executable_path/../../vendor/krpc-cpp-0.5.4/lib' "$ROOT/examples/cpp/status"
clang -c "$ROOT/examples/c/status.c" -o "$ROOT/examples/c/status.o"
clang++ $CXXFLAGS -I"$ROOT/vendor/asio-1.24.0" -I"$ROOT/vendor/protobuf-3.19.6/include" -I"$ROOT/vendor/krpc-cpp-0.5.4/include" -c "$ROOT/examples/c/status_bridge.cpp" -o "$ROOT/examples/c/status_bridge.o"
clang++ "$ROOT/examples/c/status.o" "$ROOT/examples/c/status_bridge.o" -L"$ROOT/vendor/krpc-cpp-0.5.4/lib" -lkrpc "$ROOT/vendor/protobuf-3.19.6/lib/libprotobuf.a" -lz -Wl,-headerpad_max_install_names -o "$ROOT/examples/c/status"
install_name_tool -change lib/libkrpc.0.5.4.dylib @rpath/libkrpc.0.5.4.dylib -add_rpath '@executable_path/../../vendor/krpc-cpp-0.5.4/lib' "$ROOT/examples/c/status"
clang++ $CXXFLAGS -I"$ROOT/vendor/asio-1.24.0" -I"$ROOT/vendor/protobuf-3.19.6/include" -I"$ROOT/vendor/krpc-cpp-0.5.4/include" -c "$ROOT/examples/c/control_bridge.cpp" -o "$ROOT/examples/c/control_bridge.o"
clang -c "$ROOT/examples/c/control_test.c" -o "$ROOT/examples/c/control_test.o"
clang++ "$ROOT/examples/c/control_test.o" "$ROOT/examples/c/control_bridge.o" -L"$ROOT/vendor/krpc-cpp-0.5.4/lib" -lkrpc "$ROOT/vendor/protobuf-3.19.6/lib/libprotobuf.a" -lz -Wl,-headerpad_max_install_names -o "$ROOT/examples/c/control_test"
install_name_tool -change lib/libkrpc.0.5.4.dylib @rpath/libkrpc.0.5.4.dylib -add_rpath '@executable_path/../../vendor/krpc-cpp-0.5.4/lib' "$ROOT/examples/c/control_test"
clang++ "$ROOT/examples/cpp/control_test.cpp" "$ROOT/examples/c/control_bridge.o" -L"$ROOT/vendor/krpc-cpp-0.5.4/lib" -lkrpc "$ROOT/vendor/protobuf-3.19.6/lib/libprotobuf.a" -lz -Wl,-headerpad_max_install_names -o "$ROOT/examples/cpp/control_test"
install_name_tool -change lib/libkrpc.0.5.4.dylib @rpath/libkrpc.0.5.4.dylib -add_rpath '@executable_path/../../vendor/krpc-cpp-0.5.4/lib' "$ROOT/examples/cpp/control_test"
