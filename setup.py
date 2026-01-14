"""
Setup script for RAG Personal Knowledge Management System
"""

from setuptools import setup, find_packages

setup(
    name="rag-pkm",
    version="0.1.0",
    description="RAG Personal Knowledge Management System",
    packages=find_packages(),
    install_requires=[
        "sentence-transformers>=2.2.2",
        "chromadb>=0.4.22",
        "rank-bm25>=0.2.2",
        "PyMuPDF>=1.23.0",
        "python-markdown>=3.5.1",
        "watchdog>=3.0.0",
        "ollama>=0.1.7",
        "tqdm>=4.66.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        'console_scripts': [
            'rag-pkm=src.cli.main:main',
        ],
    },
    python_requires=">=3.10",
)
