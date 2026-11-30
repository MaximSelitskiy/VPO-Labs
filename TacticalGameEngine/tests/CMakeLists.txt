cmake_minimum_required(VERSION 3.20)

find_package(GTest REQUIRED)

set(TGE_ROOT "${PROJECT_SOURCE_DIR}/TacticalGameEngine")
set(TGE_SRC "${TGE_ROOT}/src")

add_executable(tge_tests
    unit/core_domain_tests.cpp
    integration/json_repository_tests.cpp
    scenario/app_scenario_tests.cpp
    support/test_support.h
    "${TGE_SRC}/infrastcructure/persistance/json_project_repository.cpp"
    "${TGE_SRC}/adapters/shared/state-manager.cpp"
    "${TGE_SRC}/adapters/editor/menu-components.cpp"
    "${TGE_SRC}/adapters/runtime_ui/game-terminal-presenter.cpp"
)

target_include_directories(tge_tests PRIVATE
    "${TGE_SRC}"
    "${CMAKE_CURRENT_SOURCE_DIR}"
)
set_target_properties(tge_tests PROPERTIES
    CXX_STANDARD 20
    CXX_STANDARD_REQUIRED ON
)
target_link_libraries(tge_tests PRIVATE
    engine_core
    nlohmann_json::nlohmann_json
    ftxui
    GTest::gtest_main
)

add_test(NAME tge_tests COMMAND tge_tests)

# Coverage is limited to logic layers: TUI actions and build/dependency code are excluded.
find_program(TGE_GCOVR gcovr)
if (TGE_GCOVR)
    add_custom_target(coverage
        COMMAND ${CMAKE_CTEST_COMMAND} --output-on-failure
        COMMAND ${CMAKE_COMMAND} -E make_directory "${CMAKE_BINARY_DIR}/coverage"
        COMMAND "${TGE_GCOVR}"
            --root "${TGE_ROOT}"
            --filter "${TGE_SRC}/core/"
            --filter "${TGE_SRC}/adapters/shared/"
            --filter "${TGE_SRC}/infrastcructure/persistance/"
            --exclude ".*/tests/.*"
            --exclude ".*/_deps/.*"
            --exclude ".*/build.*/.*"
            --fail-under-line 70
            --print-summary
            --html-details "${CMAKE_BINARY_DIR}/coverage/index.html"
            "${CMAKE_BINARY_DIR}"
        WORKING_DIRECTORY "${CMAKE_BINARY_DIR}"
        DEPENDS tge_tests
        COMMENT "Running tests and generating coverage report"
        USES_TERMINAL
    )
else()
    message(STATUS "gcovr not found: install it to use the 'coverage' target")
endif()
