def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues

    Returns:
        list of raw lines (strings)
    """

    encodings_to_try = ["utf-8", "latin-1", "cp1252"]

    for encoding in encodings_to_try:
        try:
            with open(filename, "r", encoding=encoding) as file:
                lines = file.readlines()

            # Remove header and empty lines
            cleaned_lines = []
            for line in lines[1:]:  # skip header
                line = line.strip()
                if line:
                    cleaned_lines.append(line)

            return cleaned_lines

        except UnicodeDecodeError:
            continue

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

    print("Error: Unable to read file with supported encodings.")
    return []
