# Install script for directory: /home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen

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
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/eigen3/Eigen" TYPE FILE FILES
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Array"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Cholesky"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/CholmodSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Core"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Dense"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Eigen"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Eigen2Support"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Eigenvalues"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Geometry"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Householder"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/IterativeLinearSolvers"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Jacobi"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/LU"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/LeastSquares"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/MetisSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/OrderingMethods"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/PaStiXSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/PardisoSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/QR"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/QtAlignedMalloc"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SPQRSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SVD"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/Sparse"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SparseCholesky"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SparseCore"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SparseLU"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SparseQR"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/StdDeque"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/StdList"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/StdVector"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/SuperLUSupport"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/UmfPackSupport"
    )
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/cmake_install.cmake")

endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
