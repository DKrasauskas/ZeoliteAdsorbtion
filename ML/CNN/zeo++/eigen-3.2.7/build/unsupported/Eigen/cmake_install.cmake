# Install script for directory: /home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/usr/local")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "0")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set path to fallback-tool for dependency-resolution.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/usr/bin/objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Devel" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/eigen3/unsupported/Eigen" TYPE FILE FILES
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/AdolcForward"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/AlignedVector3"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/ArpackSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/AutoDiff"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/BVH"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/FFT"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/IterativeSolvers"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/KroneckerProduct"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/LevenbergMarquardt"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/MatrixFunctions"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/MoreVectorization"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/MPRealSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/NonLinearOptimization"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/NumericalDiff"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/OpenGLSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/Polynomials"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/Skyline"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/SparseExtra"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/unsupported/Eigen/Splines"
    )
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/unsupported/Eigen/src/cmake_install.cmake")

endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/unsupported/Eigen/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
