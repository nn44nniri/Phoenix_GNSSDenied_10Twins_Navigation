cmake_minimum_required(VERSION 3.16)
project(AirDataTwin VERSION 0.1.0 LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
add_compile_options(-Wall -Wextra -Wpedantic)
add_executable(airdata_twin src/cli.cpp)
add_library(AirDataTwin SHARED src/fmi.cpp)
set_target_properties(AirDataTwin PROPERTIES PREFIX "")
if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
 target_link_options(AirDataTwin PRIVATE -static-libstdc++ -static-libgcc)
endif()
enable_testing()
add_executable(core_test tests/core.cpp)
add_test(NAME core COMMAND core_test)
add_executable(fmi_host tests/host.c)
target_link_libraries(fmi_host PRIVATE ${CMAKE_DL_LIBS} m)
add_test(NAME fmi_c_host COMMAND fmi_host $<TARGET_FILE:AirDataTwin>)
# FMU package for the build machine; FMI 2.0 linux64 is architecture-specific.
# An ARM64 build must be packaged separately (do not mix linux64 ELF files).
set(FMU_STAGE ${CMAKE_CURRENT_BINARY_DIR}/fmu_stage)
file(MAKE_DIRECTORY ${FMU_STAGE}/binaries/linux64 ${FMU_STAGE}/resources)
add_custom_target(package_fmu ALL
 COMMAND ${CMAKE_COMMAND} -E copy ${CMAKE_CURRENT_SOURCE_DIR}/fmu/modelDescription.xml ${FMU_STAGE}/modelDescription.xml
 COMMAND ${CMAKE_COMMAND} -E copy $<TARGET_FILE:AirDataTwin> ${FMU_STAGE}/binaries/linux64/AirDataTwin.so
 COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_CURRENT_SOURCE_DIR}/fmu/resources ${FMU_STAGE}/resources
 COMMAND ${CMAKE_COMMAND} -E tar cf ${CMAKE_CURRENT_SOURCE_DIR}/fmu/AirDataTwin.fmu --format=zip modelDescription.xml binaries resources
 WORKING_DIRECTORY ${FMU_STAGE}
 DEPENDS AirDataTwin VERBATIM)
