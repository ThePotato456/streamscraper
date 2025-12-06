#!/usr/bin/env python3

"""
Logger utility for the streamscraper project.
"""


class Logger:
    """Generic logger class to print to console."""
    types = {
        "info": "[*]",
        "done": "[+]",
        "error": "[!]",
        "debug": "[#]",
    }

    @staticmethod
    def info(message):
        prefix = Logger.types.get("info", '')
        print(f"{prefix} {message}")

    @staticmethod
    def error(message):
        prefix = Logger.types.get("error", '')
        print(f"{prefix} {message}")
