def convert_A_instruction(instruction, symbol_table=None, labels=None):
    if symbol_table is None:
        symbol_table = {}
    if labels is None:
        labels = {}
    try:
        value = instruction[1:]
        if value.isdigit():
            num = int(value)
        elif value in labels:
            num = labels[value]
        elif value in symbol_table:
            num = symbol_table[value]
        else:
            num = int(value)
        if num < 0 or num > 65535:
            raise ValueError("Value out of range")
        return format(num, '016b')
    except Exception as e:
        raise Exception(f'Invalid A-instruction: {instruction} - {e}')