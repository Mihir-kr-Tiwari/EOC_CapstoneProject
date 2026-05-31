from Tables import *
def convert_C_instruction(instruction):
    dest = None
    comp = None
    jump = None
    # split dest
    if '=' in instruction:
        parts = instruction.split('=')
        dest = parts[0]
        instruction = parts[1]

        # split jump
    if ';' in instruction:
        parts = instruction.split(';')
        comp = parts[0]
        jump = parts[1]
    else:
        comp = instruction

    # Lookup binary values
    comp_bits = comp_table[comp]
    dest_bits = dest_table[dest]
    jump_bits = jump_table[jump]
    
    # construct final binary
    binary = '111' + comp_bits + dest_bits + jump_bits
    return binary

