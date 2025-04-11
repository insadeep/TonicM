# TonicM

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Development Status](https://img.shields.io/badge/status-under--development-orange)

-----

## Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Usage](#usage)
- [License](#license)
- [Citation](#citation)
- [Credits](#credits)

## Overview

TonicM is a python package containing the codes developed by Violeta Montoya-Coronado during the course of her PhD thesis at INSA Lyon. TonicM aims at estimating the contribution of different subcatchment areas to sewer overflow events. The originality of the proposed approach lies in the use of a data-based approach rather than a mechanistic approach with the goal of reducing the number of parameters to be estimated.


## Installation

TonicM is not available on PyPI yet. To install it, you can clone the repository and install it manually.

1. Clone the repository:
```bash
git clone https://github.com/your-username/tonicm.git
cd tonicm
```

2. Install the package:
```bash
python -m pip install -e .
```

## Usage

To use TonicM, please refer to the notebook provided in the `notebooks` directory. The notebook contains examples of how to use the package, including how to load data, run the model, and visualize the results.

## License

`tonicm` is distributed under the terms of the [MIT](https://spdx.org/licenses/MIT.html) license.

## Citation

If you use TonicM in your research, please cite the following paper:

Montoya-Coronado, V. A., D. Tedoldi, H. Castebrunet, P. Molle, and G. Lipeme Kouyi. “Data-Driven Methodological Approach for Modeling Rainfall-Induced Infiltration Effects on Combined Sewer Overflow in Urban Catchments.” Journal of Hydrology 632 (March 1, 2024): 130834. https://doi.org/10.1016/j.jhydrol.2024.130834.

## Credits

The main author of TonicM is Violeta Montoya-Coronado under the supervision of David Tedoldi, Hélène Castebrunet, Pierre Molle, and Georges Lipeme Kouyi.
The code has been reorganized and packaged by Nicolas Forquet (INRAE).

The package has been developed with the support of the Water Agency of the Rhône-Méditerranée-Corse (AERMC) through the project TONIC and with the support of the European Commission through the project MULTISOURCE (H2020 Grant Agreement number: 101003527).