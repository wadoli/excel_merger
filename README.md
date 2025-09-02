# ai-project-template

**A template for starting new ai projects @ Kanton Zürich.**

![GitHub License](https://img.shields.io/github/license/machinelearningZH/ai-project-template)
[![PyPI - Python](https://img.shields.io/badge/python-v3.11+-blue.svg)](https://github.com/machinelearningZH/ai-project-template)
[![GitHub Stars](https://img.shields.io/github/stars/machinelearningZH/ai-project-template.svg)](https://github.com/machinelearningZH/ai-project-template/stargazers)
[![GitHub Issues](https://img.shields.io/github/issues/machinelearningZH/ai-project-template.svg)](https://github.com/machinelearningZH/ai-project-template/issues)
[![GitHub Pull Requests](https://img.shields.io/github/issues-pr/machinelearningZH/ai-project-template.svg)](https://img.shields.io/github/issues-pr/machinelearningZH/ai-project-template)
[![Current Version](https://img.shields.io/badge/version-0.1-green.svg)](https://github.com/machinelearningZH/ai-project-template)
<a href="https://github.com/astral-sh/ruff"><img alt="linting - Ruff" class="off-glb" loading="lazy" src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json"></a>

<details>
<summary>Contents</summary>

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Project Team](#project-team)
- [Feedback and Contributing](#feedback-and-contributing)
- [License](#license)

</details>

![](imgs/example.png)

## Features

- **Minimal pyproject.toml** with `ruff` and `pre-commit`.
- **Github runners**.
- **Pre-commit config**: `ruff` and a few other checks such as secrets and large files
- **Readme template** with relevant sections for open-sourcing a project.

## Installation

Get started by:

1. Adjust the project name in pyproject.toml.
2. Rename the folder ```ai_project_template``` to the new project name
3. Rewrite this ```README.md```

```bash
# Clone the repository
git clone https://github.com/machinelearningZH/ai-project-template.git
cd ai-project-template

# Install venv and dependencies
pip3 install uv
uv venv
source .venv/bin/activate
uv sync
```

## Usage

Describe how your project is used, what requirements there are and how the code is run.

## Project Information

Describe the reason for why this project exists. Give the necessary broader context.

## Project Team

**Chantal Amrhein**, **Patrick Arnecke** – [Statistisches Amt Zürich: Team Data](https://www.zh.ch/de/direktion-der-justiz-und-des-innern/statistisches-amt/data.html)

## Feedback and Contributing

We welcome feedback and contributions! [Email us](mailto:datashop@statistik.zh.ch) or open an issue or pull request.

We use [`ruff`](https://docs.astral.sh/ruff/) for linting and formatting.

Install pre-commit hooks for automatic checks before opening a pull request:

```bash
pre-commit install
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Disclaimer

This software (the Software) incorporates the open-source model XXXXX (the Model) and has been developed according to and with the intent to be used under Swiss law. Please be aware that the EU Artificial Intelligence Act (EU AI Act) may, under certain circumstances, be applicable to your use of the Software. You are solely responsible for ensuring that your use of the Software as well as of the underlying Model complies with all applicable local, national and international laws and regulations. By using this Software, you acknowledge and agree (a) that it is your responsibility to assess which laws and regulations, in particular regarding the use of AI technologies, are applicable to your intended use and to comply therewith, and (b) that you will hold us harmless from any action, claims, liability or loss in respect of your use of the Software.
