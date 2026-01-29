# Install script for directory: /home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products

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
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/eigen3/Eigen/src/Core/products" TYPE FILE FILES
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/CoeffBasedProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralBlockPanelKernel.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixMatrixTriangular.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixMatrixTriangular_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixMatrix_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixVector.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/GeneralMatrixVector_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/Parallelizer.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointMatrixMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointMatrixMatrix_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointMatrixVector.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointMatrixVector_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/SelfadjointRank2Update.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularMatrixMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularMatrixMatrix_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularMatrixVector.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularMatrixVector_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularSolverMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularSolverMatrix_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/products/TriangularSolverVector.h"
    )
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/Core/products/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
