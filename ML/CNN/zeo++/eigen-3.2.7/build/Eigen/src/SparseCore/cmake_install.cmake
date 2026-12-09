# Install script for directory: /home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore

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
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/eigen3/Eigen/src/SparseCore" TYPE FILE FILES
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/AmbiVector.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/CompressedStorage.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/ConservativeSparseSparseProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/MappedSparseMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseBlock.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseColEtree.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseCwiseBinaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseCwiseUnaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseDenseProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseDiagonalProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseDot.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseFuzzy.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseMatrixBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparsePermutation.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseRedux.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseSelfAdjointView.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseSparseProductWithPruning.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseTranspose.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseTriangularView.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseUtil.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseVector.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/SparseView.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/SparseCore/TriangularSolver.h"
    )
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/SparseCore/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
