import json

def load_config(config_path):
    """Loads a JSON configuration file.

    Args:
        config_path (str): The path to the configuration file.

    Returns:
        dict: The configuration as a dictionary.
    """
    with open(config_path, 'r') as f:
        return json.load(f)
