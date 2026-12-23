cmake_minimum_required(VERSION 3.12)
project(FinalProjectCompiladores CXX)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(parsers main.cpp)

# Optional: `ctest` runs every example when Python 3 is available
find_package(Python3 COMPONENTS Interpreter)
if(Python3_FOUND)
    enable_testing()
    add_test(NAME examples
            COMMAND Python3::Interpreter ${CMAKE_SOURCE_DIR}/tests/run_examples.py $<TARGET_FILE:parsers>)
endif()
