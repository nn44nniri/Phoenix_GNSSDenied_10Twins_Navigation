cmake_minimum_required(VERSION 3.16)
project(EnergyTwin LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_executable(energy_twin src/cli.cpp)
add_executable(core_tests tests/core_tests.cpp)
target_include_directories(core_tests PRIVATE src)
enable_testing()
add_test(NAME numerical_core COMMAND core_tests)
add_library(EnergyTwin SHARED src/fmi.cpp)
set_target_properties(EnergyTwin PROPERTIES PREFIX "")
if(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64")
  set(FMI_PLATFORM aarch64-linux)
else()
  set(FMI_PLATFORM linux64)
endif()
add_custom_target(fmu ALL
 COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_BINARY_DIR}/fmu_stage/binaries/${FMI_PLATFORM}
 COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_BINARY_DIR}/fmu_stage/resources
 COMMAND ${CMAKE_COMMAND} -E copy ${CMAKE_SOURCE_DIR}/fmu/modelDescription.xml ${CMAKE_BINARY_DIR}/fmu_stage/modelDescription.xml
 COMMAND ${CMAKE_COMMAND} -E copy $<TARGET_FILE:EnergyTwin> ${CMAKE_BINARY_DIR}/fmu_stage/binaries/${FMI_PLATFORM}/EnergyTwin.so
 COMMAND ${CMAKE_COMMAND} -E copy ${CMAKE_SOURCE_DIR}/fmu/README.txt ${CMAKE_BINARY_DIR}/fmu_stage/resources/README.txt
 COMMAND ${CMAKE_COMMAND} -E chdir ${CMAKE_BINARY_DIR}/fmu_stage ${CMAKE_COMMAND} -E tar cf ${CMAKE_BINARY_DIR}/EnergyTwin.fmu --format=zip modelDescription.xml binaries resources
 DEPENDS EnergyTwin)
