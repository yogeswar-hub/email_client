import logging
import os

class LoggerManager:
    def __init__(self, name, level=None):
        if level is None:
            # default log level can be controlled via LOG_LEVEL env var; change default here if desired
            level_str = os.getenv("LOG_LEVEL", "INFO")
        level = getattr(logging, level_str.upper(), logging.ERROR)
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        if not self.logger.handlers:
            formatter = logging.Formatter(
                fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            ch = logging.StreamHandler()
            ch.setLevel(level)
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def get_logger(self):
        return self.logger

    @classmethod
    def setup_logger(cls, name, level=None):
        return cls(name, level).get_logger()