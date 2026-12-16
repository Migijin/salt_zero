"""
Set grains describing the minion process.
"""

import os


def grains():
    return {"pid": os.getpid()}
