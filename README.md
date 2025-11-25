# My Python Project

A blank Python project following the src layout structure.

## Project Structure

```
.
├── src/                 # Source code directory
│   └── __init__.py     # Package initialization
├── tests/              # Test directory (optional)
├── pyproject.toml      # Project configuration
├── README.md           # This file
└── .gitignore          # Git ignore rules
```

## Installation

1. Clone the repository
2. Install in development mode:
   ```bash
   pip install -e .
   ```

## Development

1. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

2. Run tests:
   ```bash
   pytest
   ```

3. Format code:
   ```bash
   black src tests
   ```

## Usage

Add your usage instructions here.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request
