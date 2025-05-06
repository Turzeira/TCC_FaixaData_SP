import logging
import sys

def get_logger(name: str):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout)  # Apenas exibe no console
        ]
    )
    return logging.getLogger(name)