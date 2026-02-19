from setuptools import setup, find_packages

setup(
    name="gemini_agent",
    version="2.1.0",
    description="Local AI agent for Gemini web automation using Playwright CDP.",
    author="Local Agent",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "playwright>=1.49.0",
        "ollama>=0.4.0",
    ],
    entry_points={
        "console_scripts": [
            "gemini-agent=local_agent:main",
        ],
    },
)
