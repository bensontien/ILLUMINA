# Use Ubuntu 22.04 as base
FROM ubuntu:22.04

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# 1. Install system dependencies and RISC-V GNU Toolchain
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    python3 \
    python3-pip \
    gcc-riscv64-linux-gnu \
    binutils-riscv64-linux-gnu \
    device-tree-compiler \
    libboost-all-dev \
    curl \
    cmake \
    ninja-build \
    wget \
    gnupg \
    lsb-release \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# 2. Install LLVM/MLIR (Using LLVM 18 to match host environment)
RUN wget -O - https://apt.llvm.org/llvm-snapshot.gpg.key | apt-key add - && \
    add-apt-repository "deb http://apt.llvm.org/jammy/ llvm-toolchain-jammy-18 main" && \
    apt-get update && apt-get install -y \
    llvm-18 \
    llvm-18-dev \
    llvm-18-tools \
    mlir-18-tools \
    libmlir-18-dev \
    lld-18 \
    && ln -s /usr/bin/mlir-opt-18 /usr/bin/mlir-opt && \
    ln -s /usr/bin/mlir-translate-18 /usr/bin/mlir-translate && \
    ln -s /usr/bin/llc-18 /usr/bin/llc

# 3. Build and Install Spike Simulator (riscv-isa-sim)
RUN git clone https://github.com/riscv-software-src/riscv-isa-sim.git /tmp/spike && \
    cd /tmp/spike && \
    mkdir build && cd build && \
    ../configure --prefix=/usr/local && \
    make -j$(nproc) && \
    make install && \
    rm -rf /tmp/spike

# 4. Build and Install RISC-V Proxy Kernel (pk)
RUN git clone https://github.com/riscv-software-src/riscv-pk.git /tmp/pk && \
    cd /tmp/pk && \
    find . -type f -name "*.[chS]" -exec sed -i 's/.*envcfg.*/\/\/ &/' {} + && \
    mkdir build && cd build && \
    ../configure --host=riscv64-linux-gnu --prefix=/usr/local/riscv-pk && \
    make -j$(nproc) && \
    make install && \
    rm -rf /tmp/pk

# Set Environment Variables for Toolchain
ENV PK_PATH=/usr/local/riscv-pk/riscv64-linux-gnu/bin/pk
ENV PATH="/usr/local/bin:${PATH}"

# 5. Setup Python Environment
WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# 6. Copy Project Files
COPY . .

# Ensure scripts are executable
RUN chmod +x run_eval.sh

# Default command
CMD ["python3", "main.py", "--help"]
