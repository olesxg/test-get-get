"""
Setup script для Receipt Screen Detector
"""
from setuptools import setup, find_packages
from pathlib import Path

# Читання README файлу
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Читання requirements
requirements = []
with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="receipt-screen-detector",
    version="1.0.0",
    author="Receipt Screen Detector Team",
    author_email="team@receipt-detector.com",
    description="Веб-сервіс для детекції знімків екрана чеків на основі PyTorch та FastAPI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/receipt-screen-detector",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Framework :: FastAPI",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
            "pre-commit>=2.17.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "receipt-detector=run:main",
            "train-receipt-detector=train:main",
        ],
    },
    include_package_data=True,
    package_data={
        "app": ["*.py"],
        "frontend": ["*.html"],
    },
    zip_safe=False,
)
