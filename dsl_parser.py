import ast
import numpy as np
import re
from mlir.ir import Context, Module, Location, InsertionPoint
from mlir.ir import F32Type, F64Type, F16Type, IntegerType, RankedTensorType, DenseElementsAttr, FunctionType
from mlir.ir import ShapedType, IndexType, IntegerAttr, FloatAttr
from mlir.dialects import func, arith, tensor, linalg, math as mlir_math

class RVVDSLMLIRParser(ast.NodeVisitor):
    def __init__(self, module: Module):
        self.module = module
        self.symbol_table = {}

    def parse_type(self, slice_node) -> RankedTensorType:
        """Whitepaper 2.1 - 2.4: Support for all types and dynamic dimension parsing."""
        if isinstance(slice_node, ast.Tuple):
            dims = []
            for element in slice_node.elts[:-1]:
                if isinstance(element, ast.Constant):
                    if element.value == '?':
                        dims.append(ShapedType.get_dynamic_size())
                    else:
                        try:
                            dims.append(int(element.value))
                        except ValueError:
                            dims.append(ShapedType.get_dynamic_size())
                elif isinstance(element, ast.Name):
                    dims.append(ShapedType.get_dynamic_size())
                else:
                    dims.append(ShapedType.get_dynamic_size())
            
            dtype_item = slice_node.elts[-1]
            if not isinstance(dtype_item, ast.Name):
                raise ValueError("Failed to parse Tensor data type.")
            
            dtype_str = dtype_item.id
            
            dtype_map = {
                "f64": F64Type.get(),
                "f32": F32Type.get(),
                "f16": F16Type.get(),
                "bf16": F16Type.get(), # Temporary fallback to f16; update to BF16Type if supported by MLIR
                "i64": IntegerType.get_signless(64),
                "i32": IntegerType.get_signless(32),
                "i16": IntegerType.get_signless(16),
                "i8":  IntegerType.get_signless(8),
                "u64": IntegerType.get_unsigned(64),
                "u32": IntegerType.get_unsigned(32),
                "u16": IntegerType.get_unsigned(16),
                "u8":  IntegerType.get_unsigned(8)
            }
            
            if dtype_str not in dtype_map:
                raise NotImplementedError(f"Unsupported RVV-DSL type: {dtype_str}")
            
            return RankedTensorType.get(dims, dtype_map[dtype_str])
        raise ValueError("Invalid Tensor type declaration. Expected format: Tensor[dim1, dim2, dtype]")

    def _get_val(self, node):
        """Helper: Retrieve MLIR Value from AST node."""
        if isinstance(node, ast.Name):
            return self.symbol_table[node.id]
        if isinstance(node, ast.Call):
            return self.process_call(node)
        return None

    def _create_empty_like(self, val):
        """Automatically infer an EmptyOp with the same shape as the input Tensor, supporting dynamic dimensions."""
        mixed_sizes = []
        for i, dim in enumerate(val.type.shape):
            if dim == ShapedType.get_dynamic_size():
                idx_type = IndexType.get()
                c = arith.ConstantOp(idx_type, IntegerAttr.get(idx_type, i))
                dim_val = tensor.DimOp(val, c.result)
                mixed_sizes.append(dim_val.result)
            else:
                mixed_sizes.append(dim)
        return tensor.EmptyOp(mixed_sizes, val.type.element_type).result

    def process_call(self, call_node: ast.Call) -> "mlir.ir.Value":
        op_name = call_node.func.id
        args = call_node.args

        # Whitepaper 4.2 Rule 5: Constant Declarations
        if op_name == "Constant":
            val = float(args[0].value)
            shape = [int(elt.value) for elt in args[1].elts]
            dtype_str = args[2].id
            
            elem_type = F64Type.get() if dtype_str == "f64" else F32Type.get()
            np_dtype = np.float64 if dtype_str == "f64" else np.float32
                
            mlir_type = RankedTensorType.get(shape, elem_type)
            dense_attr = DenseElementsAttr.get(np.full(shape, val, dtype=np_dtype), type=mlir_type)
            const_op = arith.ConstantOp(mlir_type, dense_attr)
            return const_op.result

        # Whitepaper 3.1: Math & Precision
        elif op_name == "Math":
            a = self._get_val(args[0])
            b = self._get_val(args[1])
            math_op = args[2].value
            out = self._create_empty_like(a)
            
            if math_op == "add": return linalg.add(a, b, outs=[out])
            if math_op == "sub": return linalg.sub(a, b, outs=[out])
            if math_op == "mul": return linalg.mul(a, b, outs=[out])
            if math_op == "div": return linalg.div(a, b, outs=[out])
            raise ValueError(f"Unsupported Math operation: {math_op}")

        elif op_name == "Unary":
            a = self._get_val(args[0])
            unary_op = args[1].value
            out = self._create_empty_like(a)
            
            if unary_op == "relu":
                zero = arith.ConstantOp(a.type.element_type, FloatAttr.get(a.type.element_type, 0.0))
                return linalg.map(ins=[a], outs=[out], fun=lambda x: arith.maxf(x, zero.result))
            elif unary_op == "exp":
                return linalg.map(ins=[a], outs=[out], fun=lambda x: mlir_math.exp(x))
            elif unary_op == "abs":
                return linalg.map(ins=[a], outs=[out], fun=lambda x: mlir_math.absf(x))
            raise ValueError(f"Unsupported Unary operation: {unary_op}")

        # Whitepaper 3.2: Data-Driven Control Flow
        elif op_name == "Compare":
            a, b = self._get_val(args[0]), self._get_val(args[1])
            cmp_type = args[2].value
            pred_map = {
                "gt": arith.CmpFPredicate.OGT,
                "lt": arith.CmpFPredicate.OLT,
                "eq": arith.CmpFPredicate.OEQ
            }
            pred = pred_map.get(cmp_type, arith.CmpFPredicate.OEQ)
            return arith.CmpFOp(pred, a, b).result

        elif op_name == "Select":
            mask, t_val, f_val = self._get_val(args[0]), self._get_val(args[1]), self._get_val(args[2])
            return arith.SelectOp(mask, t_val, f_val).result

        # Whitepaper 3.4: Domain-Specific Hardware Mapping
        elif op_name == "MatMul":
            a, b = self._get_val(args[0]), self._get_val(args[1])
            type0, type1 = a.type, b.type
            
            res_shape = [type0.shape[0], type1.shape[1]]
            element_type = type0.element_type 
            dyn_size = ShapedType.get_dynamic_size()
            mixed_sizes = []
            
            idx_type = IndexType.get()
            if res_shape[0] == dyn_size:
                c0 = arith.ConstantOp(idx_type, IntegerAttr.get(idx_type, 0))
                mixed_sizes.append(tensor.DimOp(a, c0.result).result) 
            else:
                mixed_sizes.append(res_shape[0]) 
                
            if res_shape[1] == dyn_size:
                c1 = arith.ConstantOp(idx_type, IntegerAttr.get(idx_type, 1))
                mixed_sizes.append(tensor.DimOp(b, c1.result).result) 
            else:
                mixed_sizes.append(res_shape[1]) 
                
            empty_op = tensor.EmptyOp(mixed_sizes, element_type)
            return linalg.matmul(a, b, outs=[empty_op.result])

        elif op_name in ["Conv2D", "Reduce", "Gather"]:
            raise NotImplementedError(f"MLIR lowering logic for operator {op_name} is not yet implemented.")
            
        raise ValueError(f"Unsupported operator: {op_name}")

    def visit_FunctionDef(self, node: ast.FunctionDef):
        func_name = node.name
        input_types = []
        arg_names = []
        for arg in node.args.args:
            arg_names.append(arg.arg)
            input_types.append(self.parse_type(arg.annotation.slice))
            
        ret_type = self.parse_type(node.returns.slice)
        func_type = FunctionType.get(input_types, [ret_type])
        
        with InsertionPoint(self.module.body):
            func_op = func.FuncOp(func_name, func_type)
            entry_block = func_op.add_entry_block()
            
            for name, mlir_arg in zip(arg_names, entry_block.arguments):
                self.symbol_table[name] = mlir_arg

            with InsertionPoint(entry_block):
                for stmt in node.body:
                    self.visit(stmt)

    def visit_Assign(self, node: ast.Assign):
        target_var = node.targets[0].id
        if isinstance(node.value, ast.Call):
            self.symbol_table[target_var] = self.process_call(node.value)

    # Whitepaper 4.2 Rule 2: Prohibit compound assignments
    def visit_AugAssign(self, node: ast.AugAssign):
        raise SyntaxError(
            "[Compilation Error] Violation of RVV-DSL Rule 2: Compound assignment operators (e.g., +=, -=) are strictly prohibited.\n"
            "Please strictly adhere to the SSA format. Rewrite the operation as: Variable = Math(A, B, 'add')"
        )

    def visit_Return(self, node: ast.Return):
        if isinstance(node.value, ast.Name):
            ret_val = self.symbol_table[node.value.id]
        elif isinstance(node.value, ast.Call):
            ret_val = self.process_call(node.value)
        else:
            raise ValueError("Return statement must be a single variable or operator call.")
        func.ReturnOp([ret_val])


# ==========================================
# Module 2 Interface Wrapper
# ==========================================
class IRTranslationModule:
    def __init__(self):
        pass

    def _generate_abi_contract(self, dsl_code: str) -> dict:
        """ABI contract generator aligned with MLIR native ABI."""
        func_match = re.search(r'def\s+([A-Za-z0-9_]+)\s*\(', dsl_code)
        if not func_match:
            raise ValueError("Failed to parse function name from DSL.")
        func_name = func_match.group(1)

        ctype_map = {
            "f64": "double", "f32": "float", "f16": "_Float16", "bf16": "__bf16",
            "i64": "int64_t", "i32": "int32_t", "i16": "int16_t", "i8": "int8_t",
            "u64": "uint64_t", "u32": "uint32_t", "u16": "uint16_t", "u8": "uint8_t"
        }

        arg_matches = re.finditer(r'([A-Za-z0-9_]+)\s*:\s*Tensor\[(.*?)\]', dsl_code)
        in_args = []
        for match in arg_matches:
            name = match.group(1)
            parts = [p.strip() for p in match.group(2).split(',')]
            in_args.append({"name": name, "dtype": parts[-1], "rank": len(parts) - 1})

        ret_match = re.search(r'->\s*Tensor\[(.*?)\]', dsl_code)
        out_arg = None
        if ret_match:
            parts = [p.strip() for p in ret_match.group(1).split(',')]
            out_arg = {"dtype": parts[-1], "rank": len(parts) - 1}

        c_args = []
        struct_defs = []
        abi_rules = []
        struct_name_out = "No Return Value"

        if out_arg:
            c_type = ctype_map.get(out_arg["dtype"], "void")
            rank = out_arg['rank']
            struct_name_out = f"MemRef_{rank}D_{out_arg['dtype']}"
            struct_def = f"typedef struct {{\n    {c_type}* allocated;\n    {c_type}* aligned;\n    int64_t offset;\n    int64_t sizes[{rank}];\n    int64_t strides[{rank}];\n}} {struct_name_out};"
            struct_defs.append(struct_def)
            c_args.append(f"{struct_name_out}* out_result")
            abi_rules.append(f"- [Output Return]: Due to the return value, the first parameter must be `{struct_name_out}*`. Note: MLIR automatically allocates memory internally.")

        for arg in in_args:
            c_type = ctype_map.get(arg["dtype"], "void")
            v_name = arg["name"]
            rank = arg["rank"]
            c_args.append(f"{c_type}* {v_name}_alloc")
            c_args.append(f"{c_type}* {v_name}_align")
            c_args.append(f"int64_t {v_name}_offset")
            for d in range(rank): c_args.append(f"int64_t {v_name}_size{d}")
            for d in range(rank): c_args.append(f"int64_t {v_name}_stride{d}")
            abi_rules.append(f"- [Input {v_name}]: Expanded into {3 + 2*rank} parameters (alloc, align, offset, sizes..., strides...).")

        structs_str = "\n".join(struct_defs)
        signature = f"{structs_str}\n\nextern void {func_name}(\n    " + ",\n    ".join(c_args) + "\n);"

        return {
            "signature": signature,
            "abi_rules": "\n".join(abi_rules),
            "out_struct_name": struct_name_out
        }

    def translate(self, dsl_code: str) -> tuple[str, dict]:
        sanitized_code = dsl_code.replace("?", "'?'")
        abi_contract = self._generate_abi_contract(dsl_code)
        
        try:
            tree = ast.parse(sanitized_code)
        except SyntaxError as e:
            raise ValueError(f"RVV-DSL syntax parsing failed: {str(e)}")

        with Context() as ctx, Location.unknown(ctx):
            ctx.allow_unregistered_dialects = False
            module = Module.create()
            
            parser = RVVDSLMLIRParser(module)
            parser.visit(tree)
            
            if not module.operation.verify():
                raise RuntimeError("Generated MLIR structure verification failed.")
                
            return str(module), abi_contract