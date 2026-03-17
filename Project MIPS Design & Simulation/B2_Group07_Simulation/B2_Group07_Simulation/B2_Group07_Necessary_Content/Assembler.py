# Define MIPS opcode mappings (serial 0 to 15)
OPCODES = {
    #HEJIKDBCGNOPFLMA
    'ori': '0000', 'and': '0001', 'srl': '0010', 'sll': '0011',
    'nor': '0100', 'subi': '0101', 'addi': '0110', 'sub': '0111',
    'or': '1000', 'beq': '1001', 'bneq': '1010', 'j': '1011',
    'andi': '1100', 'sw': '1101', 'lw': '1110', 'add': '1111'
}

# Register to binary mappings
REGISTERS = {
    '$zero': '0000', '$t0': '0001', '$t1': '0010',
    '$t2': '0011', '$t3': '0100', '$t4': '0101',
    '$sp': '0110', '$t5': '0111'
}

def assemble_instruction(instruction):
    parts = instruction.strip().split()
    op = parts[0]
    opcode = OPCODES[op]
    
    if op in {'add', 'sub', 'and', 'or', 'nor'}:  # R-type (standard)
        src1 = REGISTERS[parts[2].strip(',')]
        src2 = REGISTERS[parts[3].strip(',')]
        dest = REGISTERS[parts[1].strip(',')]
        shamt = "0000"  # No shift amount for these instructions
        binary = f"{opcode}{src1}{src2}{dest}{shamt}"
        xbinary = f"{opcode}--{src1}--{src2}--{dest}--{shamt}"
    elif op in {'sll', 'srl'}:  # R-type (shift instructions)
        src1 = "0000"  # Not used in shift operations
        src2 = REGISTERS[parts[2].strip(',')]
        dest = REGISTERS[parts[1].strip(',')]
        shamt = f"{int(parts[3]):04b}"  # Convert shift amount to binary
        binary = f"{opcode}{src1}{src2}{dest}{shamt}"
        xbinary = f"{opcode}--{src1}--{src2}--{dest}--{shamt}"
    elif op in {'addi', 'subi', 'andi', 'ori', 'beq', 'bne'}:  # I-type
        src1 = REGISTERS[parts[2].strip(',')]
        dest = REGISTERS[parts[1].strip(',')]
        immediate = to_signed_binary(int(parts[3]), 8)  # Handle signed immediate
        binary = f"{opcode}{src1}{dest}{immediate}"
        xbinary = f"{opcode}--{src1}--{dest}--{immediate}"
    elif op in {'lw', 'sw'}:  # I-type with offset addressing
        dest = REGISTERS[parts[1].strip(',')]  # Destination/source register
        offset, base = parts[2].split('(')  # Split "12($t4)" into "12" and "$t4)"
        base = REGISTERS[base.strip(')')]    # Extract the base register
        immediate = to_signed_binary(int(offset), 8)  # Handle signed offset
        binary = f"{opcode}{base}{dest}{immediate}"
        xbinary = f"{opcode}--{base}--{dest}--{immediate}"

    elif op == 'j':  # J-type
        target = f"{int(parts[1]):08b}"  # Assume numerical address
        binary = f"{opcode}{target}00000000"
        xbinary = f"{opcode}--{target}--00000000"
    else:
        raise ValueError(f"Unknown instruction: {instruction}")
    
    hexadecimal = f"{int(binary, 2):05X}"  # Convert binary to hexadecimal
    
    return xbinary, hexadecimal

def to_signed_binary(value, bits):
    """Convert a signed integer to two's complement binary of specified bit-width."""
    if value < 0:
        value = (1 << bits) + value  # Compute two's complement
    return f"{value:0{bits}b}"  # Format as zero-padded binary


# Function to process a list of MIPS instructions
def assemble_program(instructions, output_file):
    binary_list = []
    hex_list = []
    binary_list.append("0000--0110-0110--11111111")
    hex_list.append("66FF")
    for inst in instructions:
        binary, hex_value = assemble_instruction(inst)
        binary_list.append(binary)
        hex_list.append(hex_value)
    
    # Write the output to a file
    with open(output_file, 'w') as f:
        f.write("v2.0 raw\n")
        for i in range(0, len(hex_list), 8):  # 8 instructions per line
            f.write(' '.join(hex_list[i:i+8]) + '\n')
    
    return binary_list, hex_list

# Example program
instructions = [
    # "addi $sp, $sp, -4", #sp= -4
    # "addi $t0, $zero, 5", #t0= 5
    # "addi $t1, $t0, 4", #t1= 9
    # "add $t2, $t0, $t1", #t2= 14
    # "addi $t1, $t0, 4",
    # "bne $t1, $t2, 8", 
    # "and $t3, $t0, $t1",
    # "sw $t3, 12($t4)",
    # "srl $t4, $t2, 3",
    # "lw $t0, 20($t1)",
    # "sub $t1, $t1, $t0",
    # "andi $t2, $t1, 255",
    # "add $t3, $t1, $t2",
    # "sll $t4, $t3, 2",
    # "nor $t0, $t1, $t3",
    # "beq $t0, $zero, 4",
    # "subi $t1, $t2, 10",
    # "ori $t0, $t1, 15",
    # "or $t2, $t1, $t0"
]

# Assemble the program and output the file
binary_output, hex_output = assemble_program(instructions, 'instructions.txt')

# Print binary and hexadecimal instructions
for b, h in zip(binary_output, hex_output):
    print(f"Binary: {b}, Hexadecimal: {h}")


