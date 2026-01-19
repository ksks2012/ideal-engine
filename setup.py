#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from setuptools import setup  # pylint: disable=import-error
from setuptools import find_packages

setup(name="basketball-tactics",
		version="0.0.1",
		description="Basketball Tactics Editor and Simulator",
		packages=find_packages(),
		install_requires=[
			"pygame>=2.5.0",
		],
		entry_points={
			"console_scripts": [
				"basketball-tactics=basketball_tactics.ui.editor:main",
			],
		},
		classifiers=[
				"Development Status :: 3 - Alpha",
				"Intended Audience :: Developers",
				"Operating System :: POSIX",
				"Programming Language :: Python :: 3.12.3",
		],
		)

# vim: tabstop=4 shiftwidth=4
