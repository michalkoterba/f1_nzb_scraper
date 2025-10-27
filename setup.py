"""
Setup configuration for Formula 1 NZB Scraper.
"""
from setuptools import setup, find_packages
import os


def read_requirements():
    """Read requirements from requirements.txt."""
    requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    with open(requirements_path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]


def read_long_description():
    """Read long description from README.md if it exists."""
    readme_path = os.path.join(os.path.dirname(__file__), 'docs', 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "Formula 1 NZB Scraper - Automated NZB scraping and matching for Formula 1 content"


setup(
    name='f1-nzb-scraper',
    version='1.0.0',
    description='Automated NZB scraper for Formula 1 content with AI-powered episode matching',
    long_description=read_long_description(),
    long_description_content_type='text/markdown',
    author='F1 NZB Scraper Team',
    author_email='',
    url='https://github.com/yourusername/f1-nzb-scraper',

    # Package configuration
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    python_requires='>=3.9',

    # Dependencies
    install_requires=read_requirements(),

    # Entry points
    entry_points={
        'console_scripts': [
            'f1-nzb-scraper=f1_nzb_scraper.main:main',
        ],
    },

    # Classifiers
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Communications :: File Sharing',
        'Topic :: Multimedia :: Video',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: OS Independent',
    ],

    # Additional metadata
    keywords='nzb formula1 scraper sonarr nzbget automation',
    project_urls={
        'Documentation': 'https://github.com/yourusername/f1-nzb-scraper/docs',
        'Source': 'https://github.com/yourusername/f1-nzb-scraper',
        'Tracker': 'https://github.com/yourusername/f1-nzb-scraper/issues',
    },

    # Include package data
    include_package_data=True,
    zip_safe=False,
)