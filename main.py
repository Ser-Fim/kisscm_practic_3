import yaml
def mask(n: int) -> int:
    return (1 << n) - 1

def load_const(addr: int, const: int) -> bytes:
    cmd = 0
    cmd |= 14
    cmd |= (addr & mask(23)) << 4
    cmd |= (const & mask(12)) << 27
    return cmd.to_bytes(11, byteorder="little")

def mem_read(dst_addr: int, src_addr: int) -> bytes:
    cmd = 0
    cmd |= 11
    cmd |= (dst_addr & mask(23)) << 4
    cmd |= (src_addr & mask(23)) << 27
    return cmd.to_bytes(11, byteorder="little")

def mem_write(src_addr: int, ptr_to_dst_addr: int) -> bytes:
    cmd = 0
    cmd |= 9
    cmd |= (src_addr & mask(23)) << 4
    cmd |= (ptr_to_dst_addr & mask(23)) << 27
    return cmd.to_bytes(11, byteorder="little")

def popcnt(dst_addr: int, base_addr: int, offset: int) -> bytes:
    cmd = 0
    cmd |= 6
    cmd |= (base_addr & mask(23)) << 4
    cmd |= (dst_addr & mask(23)) << 27
    cmd |= (offset & mask(8)) << 50
    return cmd.to_bytes(11, byteorder="little")

assert list(load_const(933, 653)) == [
    0x5E, 0x3A, 0x00, 0x68, 0x14, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
]
assert list(mem_read(881, 39)) == [
    0x1B, 0x37, 0x00, 0x38, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
]
assert list(mem_write(927, 309)) == [
    0xF9, 0x39, 0x00, 0xA8, 0x09, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
]
assert list(popcnt(818, 758, 71)) == [
    0x66, 0x2F, 0x00, 0x90, 0x19, 0x00, 0x1C, 0x01, 0x00, 0x00, 0x00
]

code = [
    (load_const, 100, 12345),
    (load_const, 101, 67890),
    (mem_read, 200, 100),
    (popcnt, 300, 200, 10)
]

def VM(code: list[tuple], output_path: str = "program.bin"):
    binary = b''
    for instr in code:
        op, *args = instr
        binary += op(*args)

    with open(output_path, 'wb') as f_out:
        f_out.write(binary)

    size = len(binary)
    print(f"Размер сгенерированного файла: {size} байт")


def parse_asm(path: str) -> list[tuple]:
    with open(path, encoding='utf-8') as f:
        program = yaml.safe_load(f)

    code = []
    for instr in program:
        if isinstance(instr, dict):
            op_name = list(instr.keys())[0]
            args_dict = instr[op_name]

            if op_name == "load_const":
                args = [args_dict["addr"], args_dict["const"]]
            elif op_name == "mem_read":
                args = [args_dict["dst"], args_dict["src"]]
            elif op_name == "mem_write":
                args = [args_dict["src"], args_dict["ptr_to_dst"]]
            elif op_name == "popcnt":
                args = [args_dict["dst"], args_dict["base"], args_dict["offset"]]
            else:
                raise ValueError(f"Unknown operation: {op_name}")
        else:
            raise ValueError(f"Invalid instruction format: {instr}")

        match op_name:
            case "load_const": op_func = load_const
            case "mem_read":   op_func = mem_read
            case "mem_write":  op_func = mem_write
            case "popcnt":     op_func = popcnt
            case _: raise ValueError(f"Unknown op: {op_name}")

        code.append((op_func, *args))
    return code

VM(parse_asm("D:\PyCharm Community Edition 2023.2.1\jbr\pythonProject8\path.yaml"))
