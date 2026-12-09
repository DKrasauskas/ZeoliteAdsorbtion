# Install script for directory: /home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core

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
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/eigen3/Eigen/src/Core" TYPE FILE FILES
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Array.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/ArrayBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/ArrayWrapper.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Assign.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Assign_MKL.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/BandMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Block.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/BooleanRedux.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CommaInitializer.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CoreIterators.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CwiseBinaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CwiseNullaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CwiseUnaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/CwiseUnaryView.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/DenseBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/DenseCoeffsBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/DenseStorage.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Diagonal.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/DiagonalMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/DiagonalProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Dot.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/EigenBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Flagged.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/ForceAlignedAccess.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Functors.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Fuzzy.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/GeneralProduct.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/GenericPacketMath.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/GlobalFunctions.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/IO.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Map.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/MapBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/MathFunctions.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Matrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/MatrixBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/NestByValue.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/NoAlias.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/NumTraits.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/PermutationMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/PlainObjectBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/ProductBase.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Random.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Redux.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Ref.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Replicate.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/ReturnByValue.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Reverse.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Select.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/SelfAdjointView.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/SelfCwiseBinaryOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/SolveTriangular.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/StableNorm.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Stride.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Swap.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Transpose.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Transpositions.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/TriangularMatrix.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/VectorBlock.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/VectorwiseOp.h"
    "/home/dominykas/Desktop/zeo++/eigen-3.2.7/Eigen/src/Core/Visitor.h"
    )
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/Core/products/cmake_install.cmake")
  include("/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/Core/util/cmake_install.cmake")
  include("/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/Core/arch/cmake_install.cmake")

endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/home/dominykas/Desktop/zeo++/eigen-3.2.7/build/Eigen/src/Core/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
