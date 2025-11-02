#!/bin/bash

# NS3 Installation Script for Ubuntu/Debian
# This script installs NS3 and all required dependencies

echo "=================================="
echo "NS3 Installation Script"
echo "=================================="

# Update system
echo "Updating system packages..."
sudo apt-get update

# Install NS3 dependencies
echo "Installing NS3 dependencies..."
sudo apt-get install -y \
    g++ \
    python3 \
    python3-dev \
    pkg-config \
    sqlite3 \
    python3-setuptools \
    git \
    qt5-default \
    mercurial \
    gir1.2-goocanvas-2.0 \
    python3-gi \
    python3-gi-cairo \
    python3-pygraphviz \
    gir1.2-gtk-3.0 \
    ipython3 \
    tcpdump \
    wireshark \
    libxml2 \
    libxml2-dev \
    cmake \
    build-essential \
    libsqlite3-dev

# Download NS3
echo ""
echo "Downloading NS3..."
cd ~ || exit 1

NS3_VERSION="3.38"
NS3_FILE="ns-allinone-${NS3_VERSION}.tar.bz2"
NS3_URL="https://www.nsnam.org/releases/${NS3_FILE}"

if [ ! -f "$NS3_FILE" ]; then
    wget "$NS3_URL"
else
    echo "NS3 archive already downloaded"
fi

# Extract NS3
echo "Extracting NS3..."
tar xjf "$NS3_FILE"

# Navigate to NS3 directory
cd "ns-allinone-${NS3_VERSION}/ns-${NS3_VERSION}" || exit 1

# Configure NS3
echo ""
echo "Configuring NS3..."
./ns3 configure --enable-examples --enable-tests

# Build NS3
echo ""
echo "Building NS3 (this may take 15-30 minutes)..."
./ns3 build

# Test installation
echo ""
echo "Testing NS3 installation..."
./ns3 run hello-simulator

if [ $? -eq 0 ]; then
    echo ""
    echo "=================================="
    echo "NS3 Installation Successful!"
    echo "=================================="
    echo "NS3 installed at: ~/ns-allinone-${NS3_VERSION}/ns-${NS3_VERSION}"
    echo ""
    echo "Next steps:"
    echo "1. Update the NS3_PATH in run_simulation.sh"
    echo "2. Copy network_topology.cc to NS3 scratch directory"
    echo "3. Run the simulation"
else
    echo ""
    echo "ERROR: NS3 installation failed"
    echo "Please check the error messages above"
    exit 1
fi
