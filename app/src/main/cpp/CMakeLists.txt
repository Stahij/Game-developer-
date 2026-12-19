cmake_minimum_required(VERSION 3.22.1)
project(pr2engine LANGUAGES CXX)

add_library(
    pr2engine
    SHARED
    engine.cpp
)

target_compile_features(pr2engine PRIVATE cxx_std_20)
target_compile_options(pr2engine PRIVATE -Wall -Wextra -Werror)

find_library(android_log log)
target_link_libraries(pr2engine PRIVATE ${android_log})
