cmake_minimum_required(VERSION 3.16)
project(LandingTwin LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_executable(landing_twin src/main.cpp)
add_library(LandingTwin SHARED src/fmu.cpp)
set_target_properties(LandingTwin PROPERTIES PREFIX "")
add_executable(core_test tests/core_test.cpp)
target_include_directories(core_test PRIVATE src)
add_executable(fmi_host tests/host.cpp)
target_link_libraries(fmi_host PRIVATE ${CMAKE_DL_LIBS})
include(CTest)
foreach(t 1 2 3 4 5 6 7 8 9 10 11 12 13)
 add_test(NAME Synthetic_T${t} COMMAND core_test ${t})
endforeach()
add_test(NAME FMI_independent_dlopen COMMAND fmi_host $<TARGET_FILE:LandingTwin>)
add_test(NAME CLI_bench COMMAND landing_twin bench --config ${CMAKE_CURRENT_SOURCE_DIR}/config/bench.cfg --output ${CMAKE_CURRENT_BINARY_DIR}/bench.jsonl --end 0.3)
add_test(NAME CLI_report COMMAND landing_twin report --case contact_bench: --from 0.1 --to 0.2 --input ${CMAKE_CURRENT_BINARY_DIR}/bench.jsonl --output ${CMAKE_CURRENT_BINARY_DIR}/report.html)
set_tests_properties(CLI_report PROPERTIES DEPENDS CLI_bench)

add_test(NAME Equation20_residual COMMAND core_test 20)
add_test(NAME Equation22_joint_covariance COMMAND core_test 22)
add_test(NAME Equation23_force_covariance COMMAND core_test 23)
add_test(NAME Equation13_event_window COMMAND core_test 130)

# Package the existing FMI 2.0 model automatically, without Python or zip CLI.
# FMI 2.0 linux64 is the verified x86-64 layout for this release. Do not
# silently label an ARM binary as the tested x86-64 FMU.
set(_fmu_platform_default "")
if(CMAKE_SYSTEM_NAME STREQUAL "Linux" AND CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|AMD64|amd64)$" AND CMAKE_SIZEOF_VOID_P EQUAL 8)
 set(_fmu_platform_default "linux64")
endif()
set(LANDING_FMU_PLATFORM "${_fmu_platform_default}" CACHE STRING "FMI 2.0 host-specific binary directory; empty disables FMU packaging on unverified platforms")
if(LANDING_FMU_PLATFORM)
 if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR NOT LANDING_FMU_PLATFORM MATCHES "^[A-Za-z0-9_-]+$")
  message(FATAL_ERROR "FMU packaging requires Linux and a simple host-specific platform directory")
 endif()
 if(NOT LANDING_FMU_PLATFORM STREQUAL _fmu_platform_default)
  message(WARNING "Explicit FMI platform '${LANDING_FMU_PLATFORM}' is unverified for ${CMAKE_SYSTEM_PROCESSOR}; validate with target host before distribution")
 endif()
 set(FMU_ARCHIVE "${CMAKE_CURRENT_BINARY_DIR}/fmu/LandingTwin.fmu")
 set(FMU_STAGE "${CMAKE_CURRENT_BINARY_DIR}/fmu_stage")
 file(GLOB_RECURSE FMU_RESOURCES CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/fmu/resources/*")
 add_custom_command(OUTPUT "${FMU_ARCHIVE}"
  COMMAND "${CMAKE_COMMAND}"
   "-DARCHIVE=${FMU_ARCHIVE}" "-DSTAGE=${FMU_STAGE}"
   "-DMODEL_XML=${CMAKE_CURRENT_SOURCE_DIR}/fmu/modelDescription.xml"
   "-DRESOURCE_DIR=${CMAKE_CURRENT_SOURCE_DIR}/fmu/resources"
   "-DBINARY=$<TARGET_FILE:LandingTwin>" "-DPLATFORM=${LANDING_FMU_PLATFORM}"
   -P "${CMAKE_CURRENT_SOURCE_DIR}/cmake/PackageFMU.cmake"
  DEPENDS LandingTwin "${CMAKE_CURRENT_SOURCE_DIR}/fmu/modelDescription.xml"
   ${FMU_RESOURCES} "${CMAKE_CURRENT_SOURCE_DIR}/cmake/PackageFMU.cmake"
  VERBATIM COMMENT "Packaging fmu/LandingTwin.fmu")
 add_custom_target(fmu_package ALL DEPENDS "${FMU_ARCHIVE}")
 if(BUILD_TESTING AND NOT CMAKE_CROSSCOMPILING)
  add_test(NAME FMI_packaged_archive
   COMMAND "${CMAKE_COMMAND}" "-DARCHIVE=${FMU_ARCHIVE}"
   "-DWORK=${CMAKE_CURRENT_BINARY_DIR}/fmu_archive_test"
   "-DMODEL_XML=${CMAKE_CURRENT_SOURCE_DIR}/fmu/modelDescription.xml"
   "-DBINARY=$<TARGET_FILE:LandingTwin>" "-DRESOURCE_DIR=${CMAKE_CURRENT_SOURCE_DIR}/fmu/resources"
   "-DPLATFORM=${LANDING_FMU_PLATFORM}" "-DHOST=$<TARGET_FILE:fmi_host>"
   -P "${CMAKE_CURRENT_SOURCE_DIR}/cmake/TestFMUArchive.cmake")
 endif()
else()
 message(STATUS "FMU archive packaging disabled for unverified platform ${CMAKE_SYSTEM_NAME}/${CMAKE_SYSTEM_PROCESSOR}; CLI and shared library targets remain available")
endif()
