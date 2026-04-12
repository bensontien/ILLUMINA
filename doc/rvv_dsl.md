# RVV-DSL Language Specification Whitepaper

### 1. Core Design Philosophy

RVV-DSL acts as an intermediate layer between high-level algorithms and MLIR/RVV, designed to maximize hardware performance and eliminate the space for LLMs to generate hallucinations. Its design strictly adheres to five core principles:

1. **Host-Kernel Separation**
   * **Rule**: Comprehensively ban the `main` function, pointer arithmetic, I/O, and dynamic memory allocation.
   * **Benefit**: RVV-DSL exclusively handles pure mathematical operations. System state management is delegated to the host language (C/C++), ensuring the purity and safety of cross-platform calls.
2. **Declarative & Stateless Abstraction**
   * **Rule**: Strictly prohibit loop control structures (`for`/`while`) as well as the reassignment and accumulation of variables.
   * **Benefit**: Forces the use of tensor formula expressions, fundamentally eliminating data dependencies (Data Hazards) and ensuring the backend compiler can perform global vectorization without ambiguity.
3. **Data-Driven Control Flow**
   * **Rule**: Ban `if-else` branching syntax, mandating the use of Masking and Select operations instead.
   * **Benefit**: Eliminates the penalty of CPU branch prediction failures and perfectly interfaces with the RISC-V RVV hardware masking mechanism, keeping the vector pipeline fully utilized.
4. **Explicit Memory Layout**
   * **Rule**: Discard traditional pointer calculations. For sparse matrices or specific data layouts, provide built-in memory geometric transformation primitives (e.g., indirect access via `Gather`/`Scatter`, structure de-interleaving via `Zip`/`Unzip`, and translation via `Shift`).
   * **Benefit**: Makes memory access patterns explicit, preventing the compiler from making erroneous memory stride inferences during static analysis.
5. **Hardware-Mapped Primitives**
   * **Rule**: Provide a set of mathematical primitives with high orthogonality (e.g., `ComplexTensor`, `Bitwise`, `FMA`).
   * **Benefit**: Primitive designs correspond 1:1 directly to RVV hardware instruction characteristics, supporting cross-domain acceleration—from AI inference and DSP to cryptography—with the most concise syntax.

---

## 2. Type System

### 2.1 Base Scalar Types
| Category | Type Identifier | Description | RVV Mapping (SEW) |
| :--- | :--- | :--- | :--- |
| Signed Int | `i8`, `i16`, `i32`, `i64` | Standard signed integers | `e8`, `e16`, `e32`, `e64` |
| Unsigned Int | `u8`, `u16`, `u32`, `u64` | Standard unsigned integers | `e8`, `e16`, `e32`, `e64` |
| IEEE 754 Float | `f16`, `f32`, `f64` | Half, single, and double precision floats | `e16`, `e32`, `e64` |

### 2.2 Edge AI Quantization Types
| Type Identifier | Description | Application Scenarios & Compiler Behavior |
| :--- | :--- | :--- |
| `bf16` | Brain Float 16 | Sacrifices mantissa precision for a dynamic range equivalent to `f32`, natively mapping to MLIR `bf16`. |
| `i4`, `u4` | Sub-byte Quantization | Targeted for extreme edge inference. The MLIR backend automatically handles bit-masking and unpacking, eliminating manual bitwise operations. |

### 2.3 DSP & Telecom Types
| Type Identifier | Composition | Application Scenarios & Compiler Behavior |
| :--- | :--- | :--- |
| `complex32` | Real `f16` + Imag `f16` | Suitable for radar signals and FFT. |
| `complex64` | Real `f32` + Imag `f32` | Automatically triggers RVV Segment Load (`vlseg2e32.v`) to perform hardware-level Array of Structures (AoS) de-interleaving. |

### 2.4 Tensor Wrapper
All scalar data must be encapsulated within a `Tensor` container to comply with SSA syntax, supporting both static and dynamic shape declarations.

* **Syntax Definition:** `Tensor[Dimension_1, Dimension_2, ..., Data_Type]`
* **Static Shapes:**
  Provides deterministic dimensions, assisting JEPA predictive models in making precise memory tiling (Tile Size) decisions.
  *Example:* `A: Tensor[32, 32, bf16]`
* **Dynamic Shapes:**
  Uses `?` to denote unknown dimensions, adapting to the Vector Length Agnostic (VLA) hardware characteristics of RISC-V.
  *Example:* `ImageBuffer: Tensor[?, u8]`

---

## 3. Core Primitives

The standard primitive library of RVV-DSL adheres to the "Static Single Assignment (SSA)" and "Stateless" principles. Both inputs and outputs are strictly mandated to be tensor types.

### 3.1 Math & Precision
*Target Scenarios: Conventional scalar loop conversion, preventing overflow in Edge AI mixed-precision inference.*

| Primitive Signature | Function Description | RVV / MLIR Mapping Feature |
| :--- | :--- | :--- |
| `Math(A, B, op)` | Base operations (`op` = `add`, `sub`, `mul`, `div`) | Maps to `linalg.generic` base arithmetic |
| `Unary(A, op)` | Unary functions (`op` = `exp`, `log`, `abs`, `relu`) | Maps to MLIR `math` dialect |
| `WideningMul(A, B)` | Precision promotion multiplication (e.g., `i8` * `i8` $\rightarrow$ `i32`) | Maps to RVV widening multiply (`vwmul.vv`) |
| `Cast(A, type)` | Explicit type casting | Maps to MLIR `arith.extsi` / `truncf` |

### 3.2 Data-Driven Control Flow
*Target Scenarios: Eliminating if-else branch prediction errors, Early Exit mechanisms, extremum search.*

| Primitive Signature | Function Description | RVV / MLIR Mapping Feature |
| :--- | :--- | :--- |
| `Compare(A, B, op)` | Generates boolean tensor masks (`op` = `eq`, `gt`, `lt`) | Maps to RVV mask generation (`vmseq.vv`, etc.) |
| `Select(Mask, T_A, F_B)`| Selects output based on mask (Replaces `if-else`) | Maps to RVV mask merge (`vmerge.vvm`) |
| `Reduce(A, axis, op)` | Dimensionality reduction (`op` = `sum`, `max`, `min`) | Maps to RVV vector reduction (`vredsum.vs`) |
| `ArgMax(A, axis)` | Finds the index of the maximum value (Common in Softmax) | Maps to RVV `vredmax` combined with index registers |

### 3.3 Spatial & Memory Transforms
*Target Scenarios: Sparse matrices, Sliding windows (Stencil), AoS to SoA de-interleaving.*

| Primitive Signature | Function Description | RVV / MLIR Mapping Feature |
| :--- | :--- | :--- |
| `Gather(Src, Idx)` | Indirect read based on an index tensor | Maps to RVV vector gather (`vlxei.v`) |
| `Scatter(Data, Idx, Dst)`| Indirect write based on an index tensor | Maps to RVV vector scatter (`vsxei.v`) |
| `Shift(A, offset, axis)` | Tensor translation (handling adjacent element ops) | Maps to RVV slide instructions (`vslideup/down`) |
| `Zip(A, B, ...)` | Interleaves and packs multiple tensors (SoA $\rightarrow$ AoS) | Maps to RVV Segment Store (`vsseg.v`) |
| `Unzip(A, N)` | Splits interleaved data into N tensors (AoS $\rightarrow$ SoA)| Maps to RVV Segment Load (`vlseg.v`) |
| `Slice(A, start, end)` | Extracts a local subset of a tensor | Maps to MLIR `tensor.extract_slice` |

### 3.4 Domain-Specific Hardware Mapping
*Target Scenarios: High-Performance Computing (HPC), Digital Signal Processing (DSP), Cryptography.*

| Primitive Signature | Function Description | RVV / MLIR Mapping Feature |
| :--- | :--- | :--- |
| `MatMul(A, B)` | Matrix Multiplication | Maps to MLIR `linalg.matmul` |
| `Conv2D(A, W, stride)` | 2D Image Convolution | Maps to MLIR `linalg.conv_2d` |
| `FMA(A, B, C)` | Fused Multiply-Add ($A \times B + C$) | Maps to RVV fused multiply-add (`vmacc.vv`) |
| `ComplexMul(A, B)` | Complex tensor multiplication (DSP specific) | Automatically unrolls into real/imaginary FMA ops |
| `Bitwise(A, B, op)` | Bitwise logic (`op` = `and`, `or`, `xor`, `shl`) | Maps to RVV vector bitwise instructions (`vxor.vv`, etc.) |

---

## 4. Kernel Packaging

This specification defines the use of the `def` keyword to encapsulate base primitives and types into a compilable "Kernel". A Kernel is the smallest execution unit when translating RVV-DSL to MLIR `func.func`.

### 4.1 Syntax Template
RVV-DSL adopts SSA syntax. All operations must be encapsulated within a `def` block. The standard format is as follows:

```
def Kernel_Name(Arg1: Tensor[...], Arg2: Tensor[...]) -> Tensor[...]:
    # Static Single Assignment Block (SSA Block)
    Var_1 = Primitive_A(Arg1, ...)
    Var_2 = Primitive_B(Var_1, Arg2)
    
    return Var_2
```

### 4.2 Structural Rules
When parsing a `def` block, the compiler parser will strictly enforce the following five rules. Violating any rule will trigger a Syntax Error:

* **Rule 1: Strict Type Signature**
  The function name and input parameters must explicitly declare tensor dimensions and data types. The return type must be clearly defined after the arrow `->`.
  *(Parser Perspective: Maps directly to the I/O type configuration of the MLIR function.)*

* **Rule 2: Static Single Assignment (SSA)**
  Compound assignment operators (e.g., `+=`, `-=`) are prohibited. Variable names on the left side of the equals sign can only be declared and assigned once during the function's lifecycle.
  *(Parser Perspective: Variables correspond sequentially to MLIR virtual registers, such as `%0`, `%1`.)*

* **Rule 3: Pure Function & Stateless**
  Reading or modifying global variables is prohibited. The source of operational data is restricted solely to "passed parameters" or "explicitly declared constant tensors."
  *(Parser Perspective: Ensures the closure of the Data Flow Graph (DFG), guaranteeing the safety of parallelization and vectorization.)*

* **Rule 4: Single Return Value Constraint**
  The function must end with a `return` statement and is only allowed to return a single tensor variable. Tuples or multiple return values are not supported.
  *(Parser Perspective: Corresponds directly to MLIR `func.return`, simplifying the complexity of ABI design.)*

* **Rule 5: Strict Constant Declaration**
  Writing numeric literals directly (e.g., `0.0`) in primitives for mixed operations is prohibited. Scalars must be explicitly lifted into constant tensors via the `Constant(value, shape, type)` primitive.
  *(Parser Perspective: Eliminates the inference of Implicit Broadcasting, directly generating MLIR `arith.constant` operations.)*

### 4.3 Standard Example
Below is a kernel packaging example of "Matrix Multiplication combined with a ReLU activation function" that complies with the RVV-DSL specification:

```
def MatMul_ReLU(A: Tensor[32, 32, f32], B: Tensor[32, 32, f32]) -> Tensor[32, 32, f32]:
    
    # Complies with Rule 5: Explicitly lift scalar to a constant tensor
    Zero_Tensor = Constant(0.0, [32, 32], f32)
    
    # Complies with Rule 2 & 3: SSA assignment and depends on passed parameters
    Raw_Matrix = MatMul(A, B)
    Mask_Pos = Compare(Raw_Matrix, Zero_Tensor, "gt")
    Activated_Matrix = Select(Mask_Pos, Raw_Matrix, Zero_Tensor)
    
    # Complies with Rule 4: Returns only a single Tensor
    return Activated_Matrix
```