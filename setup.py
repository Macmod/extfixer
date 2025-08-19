from setuptools import setup, find_packages

setup(
    name="extfixer",
    version="1.0.0",
    py_modules=["extfixer"],
    entry_points={
        "console_scripts": [
            "extfixer=extfixer:main",
        ],
    },
    install_requires=[],
    extras_require={
        "dev": ["pytest"],
    },
    python_requires=">=3.6",
    author="Artur Marzano",
    author_email="zz.mcmd@gmail.com",
    description="A utility to fix incorrect file extensions based on MIME types",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/Macmod/extfixer",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Topic :: Utilities",
    ],
)

