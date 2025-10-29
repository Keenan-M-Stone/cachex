from setuptools import setup, find_packages

setup(
    name="cachex",
    version="0.1.0",
    author="Keenan Stone",
    description="A collection of Python utilities for smart caching, dictionary manipulation, and JSON/SQLite translation.",
    packages=find_packages(),
    python_requires=">=3.9",
    license="MIT",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
)
