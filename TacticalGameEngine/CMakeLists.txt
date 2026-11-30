# CMakeList.txt : Top-level CMake project file, do global configuration
# and include sub-projects here.
#
cmake_minimum_required (VERSION 3.10)

# Enable Hot Reload for MSVC compilers if supported.
if (POLICY CMP0141)
  cmake_policy(SET CMP0141 NEW)
  set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT "$<IF:$<AND:$<C_COMPILER_ID:MSVC>,$<CXX_COMPILER_ID:MSVC>>,$<$<CONFIG:Debug,RelWithDebInfo>:EditAndContinue>,$<$<CONFIG:Debug,RelWithDebInfo>:ProgramDatabase>>")
endif()

project ("TacticalGameEngine.SOLUTION")

# Generate compile_commands.json for clangd/IntelliSense.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

option(TGE_BUILD_TESTS "Build Tactical Game Engine tests" OFF)
option(TGE_ENABLE_COVERAGE "Instrument code for gcovr/lcov" OFF)

if (TGE_ENABLE_COVERAGE)
    if (NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        message(FATAL_ERROR "TGE_ENABLE_COVERAGE requires GCC or Clang.")
    endif()
    set(TGE_BUILD_TESTS ON CACHE BOOL "Build Tactical Game Engine tests" FORCE)
    add_compile_options(--coverage -O0 -g)
    add_link_options(--coverage)
endif()


# Include sub-projects.
add_subdirectory ("TacticalGameEngine")

if (TGE_BUILD_TESTS)
    enable_testing()
    add_subdirectory (tests)
endif()
