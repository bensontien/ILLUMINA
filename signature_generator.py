import re

def generate_c_signature_from_dsl(dsl_code: str) -> dict:
    """
    Extract a highly generalized C language extern declaration and ABI metadata from RVV-DSL.
    Returns a dictionary containing: 'signature' (C declaration string) and 'abi_info' (prompt text for LLM).
    """
    func_match = re.search(r'def\s+([A-Za-z0-9_]+)\s*\(', dsl_code)
    if not func_match:
        raise ValueError("Failed to parse function name from DSL")
    func_name = func_match.group(1)

    # Type mapping based on Whitepaper 2.1-2.3 (C standard types)
    ctype_map = {
        "f64": "double*", "f32": "float*", "f16": "_Float16*", "bf16": "__bf16*",
        "i64": "int64_t*", "i32": "int32_t*", "i16": "int16_t*", "i8": "int8_t*",
        "u64": "uint64_t*", "u32": "uint32_t*", "u16": "uint16_t*", "u8": "uint8_t*"
    }

    args_info = []

    # Process input parameters
    arg_matches = re.finditer(r'([A-Za-z0-9_]+)\s*:\s*Tensor\[(.*?)\]', dsl_code)
    for match in arg_matches:
        args_info.append({"name": match.group(1), "tensor_def": match.group(2)})

    # Process return value (converted to an output pointer)
    ret_match = re.search(r'->\s*Tensor\[(.*?)\]', dsl_code)
    if ret_match:
        args_info.append({"name": "out_result", "tensor_def": ret_match.group(1)})

    # Dynamically expand MemRef ABI and collect symbolic dimensions
    c_args = []
    symbolic_dims = set()
    abi_descriptions = []

    for arg in args_info:
        parts = [p.strip() for p in arg["tensor_def"].split(',')]
        dtype_dsl = parts[-1]
        rank = len(parts) - 1

        for p in parts[:-1]:
            if not p.isdigit() and p != '?':
                symbolic_dims.add(p)

        c_type = ctype_map.get(dtype_dsl, "void*")
        v_name = arg["name"]

        # Expand MLIR ABI: 2 pointers + 1 offset + rank sizes + rank strides
        c_args.append(f"{c_type} {v_name}_alloc")
        c_args.append(f"{c_type} {v_name}_align")
        c_args.append(f"long {v_name}_offset")
        for d in range(rank):
            c_args.append(f"long {v_name}_size{d}")
        for d in range(rank):
            c_args.append(f"long {v_name}_stride{d}")

        abi_descriptions.append(f"- `{v_name}` (Rank {rank}, {dtype_dsl}): Requires {3 + 2*rank} parameters (alloc, align, offset, {rank} sizes, {rank} strides)")

    # Assemble the final C signature with dynamic dimensions placed first
    dim_args = [f"int {d}" for d in sorted(list(symbolic_dims))]
    all_args = dim_args + c_args

    signature = f"extern void {func_name}(\n    " + ",\n    ".join(all_args) + "\n);"

    return {
        "signature": signature,
        "abi_info": "\n".join(abi_descriptions)
    }