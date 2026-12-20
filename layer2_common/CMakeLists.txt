cmake_minimum_required(VERSION 3.16)
project(tddt_layer2_common LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
# Shared implementation only. Domain CMake projects are owned by DT1 and DT2.
add_library(tddt_fmi_runtime STATIC src/common/fmi2_runtime.cpp)
target_include_directories(tddt_fmi_runtime PUBLIC src/common)
