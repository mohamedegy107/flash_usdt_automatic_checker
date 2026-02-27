import logging

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)

def clean_hex(value: str) -> str:
    """Ensure hexadecimal strings start with 0x and are strictly lowercase."""
    val = str(value).lower()
    if not val.startswith("0x"):
        val = "0x" + val
    return val

def hex_to_int(hex_val: str) -> int:
    """Convert hex string (potentially missing 0x) to int."""
    return int(clean_hex(hex_val), 16)
