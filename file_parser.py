from abc import ABC, abstractmethod

class BaseParser(ABC):
    @abstractmethod
    def parse(self, filepath: str) -> str:
        pass
      
class TextParser(BaseParser):
    def parse(self, filepath: str) -> str:
      try:
        with open(filepath, "r") as f:
            return f.read()
      except FileNotFoundError:
            raise ValueError(f"File not found: {filepath}")
      except PermissionError:
            raise ValueError(f"Permission denied: {filepath}")
      except IsADirectoryError:
            raise ValueError(f"Expected a file, got a directory: {filepath}")
      except UnicodeDecodeError:
            raise ValueError(f"Unable to decode file as text: {filepath}")
      except OSError as e:
            raise ValueError(f"Error reading file {filepath}: {e}") 