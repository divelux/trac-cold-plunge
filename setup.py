#!/usr/bin/env python
from setuptools import setup

setup(
    name='TracColdPlunge',
    version='1.0.0',
    description='PlungeIce and PlungeTub wiki macros for Trac: ice needed for an ice bath, cold plunge tub volume and fill line',
    long_description=open('README.md', encoding='utf-8').read(),
    long_description_content_type='text/markdown',
    author='DIVELUX Inc.',
    url='https://github.com/divelux/trac-cold-plunge',
    license='MIT',
    packages=['tracplunge'],
    install_requires=['Trac>=1.4'],
    python_requires='>=3.7',
    entry_points={'trac.plugins': ['tracplunge.macros = tracplunge.macros']},
    classifiers=['Framework :: Trac', 'License :: OSI Approved :: MIT License', 'Programming Language :: Python :: 3'],
    zip_safe=True,
)
