# Excel merger

## Features

- Merges multiple Excel files' worksheets into a single output file
- Maintains column consistency across all worksheets
- Adds source file and sheet name columns to the output
- Handles column order matching
- Removes empty rows
- Provides detailed logging of the merge operation
- Robust error handling
- User-friendly command-line interface

## Installation

Get started by:

```bash
# Clone the repository
git clone https://github.com/wadoli/excel_merger.git
cd excel_merger

# Install venv and dependencies
pipx install uv
uv venv
source .venv/bin/activate
uv sync
```

## Usage

Here's how to use the script:

1. Basic usage (merge all sheets from two Excel files):
```
python excel_merger.py -o merged_output.xlsx inputfile1.xlsx inputfile2.xlsx
```

2. Exclude specific sheets:
```
python excel_merger.py -o merged_output.xlsx -e "inputfile1.xlsx:Sheet3,Summary;inputfile2.xlsx:Hidden" inputfile1.xlsx inputfile2.xlsx
```

3. Enable verbose logging:
```
python excel_merger.py -v -o merged_output.xlsx inputfile1.xlsx inputfile2.xlsx
```


## Project Information

This project exists because we often collect the same information on different municipalities in Excel files using the same table layout.

## Project Team

**Oliver Waddell** – [Built Heritage Service at the Canton of Zürich](https://www.zh.ch/de/baudirektion.html)

## Feedback and Contributing

We welcome feedback and contributions! Just open an issue or pull request.

We use [`ruff`](https://docs.astral.sh/ruff/) for linting and formatting.

Install pre-commit hooks for automatic checks before opening a pull request:

```bash
pre-commit install
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Disclaimer

By using this Software, you acknowledge and agree that you will hold us harmless from any action, claims, liability or loss in respect of your use of the Software.
