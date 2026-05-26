cmake_minimum_required(VERSION 3.16)

project(BrainStimControl VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(brainstim_core
    src/closed_loop_controller.cpp
    src/electrode_grid.cpp
    src/mock_backend.cpp
    src/protocol.cpp
    src/protocol_compiler.cpp
    src/protocol_validator.cpp
    src/rhx_tcp_commands.cpp
    src/signal_processing.cpp
    src/spatial_hotspot.cpp
    src/stream_processor.cpp
    src/threshold_controller.cpp
)

target_include_directories(brainstim_core
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(brainstim_core PUBLIC cxx_std_17)
set_target_properties(brainstim_core PROPERTIES POSITION_INDEPENDENT_CODE ON)

option(BRAINSTIM_BUILD_PYTHON_BINDINGS "Build optional pybind11 Python module" OFF)
if(BRAINSTIM_BUILD_PYTHON_BINDINGS)
    set(PYBIND11_FINDPYTHON ON)
    find_package(pybind11 CONFIG REQUIRED)
    pybind11_add_module(intan_api bindings/intan_api_pybind.cpp)
    target_link_libraries(intan_api PRIVATE brainstim_core)
endif()

add_executable(brainstim_demo src/brainstim_demo.cpp)
target_link_libraries(brainstim_demo PRIVATE brainstim_core)

include(CTest)
if(BUILD_TESTING)
    add_executable(brainstim_core_tests tests/test_core.cpp)
    target_link_libraries(brainstim_core_tests PRIVATE brainstim_core)
    add_test(NAME brainstim_core_tests COMMAND brainstim_core_tests)

    find_program(NODE_EXECUTABLE node)
    if(NODE_EXECUTABLE)
        add_test(
            NAME full_demo_smoke
            COMMAND ${NODE_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/full_demo_smoke.js
        )
    endif()

    find_package(Python3 COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
        add_test(
            NAME python_facade
            COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_python_facade.py
        )
        add_test(
            NAME software_acceptance_report
            COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_CURRENT_SOURCE_DIR}/python/run_software_acceptance.py
                    --config ${CMAKE_CURRENT_SOURCE_DIR}/config/software_demo_config.json
                    --report ${CMAKE_CURRENT_BINARY_DIR}/software_acceptance_report.json
                    --quiet
        )
        if(BRAINSTIM_BUILD_PYTHON_BINDINGS)
            add_test(
                NAME pybind_facade
                COMMAND ${CMAKE_COMMAND} -E env
                        "PYTHONPATH=$<TARGET_FILE_DIR:intan_api>"
                        ${Python3_EXECUTABLE}
                        ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_pybind_facade.py
            )
        endif()
    endif()
endif()
