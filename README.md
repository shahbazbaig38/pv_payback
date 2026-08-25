# PV Payback

Interactive Streamlit dashboard for estimating solar photovoltaic production,
savings, and payback for locations in Finland.

The dashboard uses the `finpv` package to calculate PV output from PVGIS
irradiance data and presents the results with interactive Plotly charts.

## Features

- Select a Finnish city or enter custom latitude and longitude coordinates.
- Configure system size, installation cost, panel tilt, azimuth, and system
	losses.
- Model self-consumption, exported electricity, electricity-price inflation,
	discount rate, panel degradation, and system lifetime.
- View annual production, specific yield, first-year savings, simple payback,
	and net present value (NPV).
- Explore monthly production, cumulative cash flow, yearly savings, energy
	allocation, lifetime degradation, and a detailed monthly breakdown.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- Python 3.14 or newer (managed automatically by `uv` when needed)
- Internet access when calculating results, because PVGIS data is fetched
	through `finpv`

## Installation

Install `uv`, then sync the project dependencies from the project directory:

```powershell
uv sync
```

This creates a project virtual environment in `.venv` and installs the
dependencies declared in `pyproject.toml`.

## Running the dashboard

If the environment has already been synced, start Streamlit with:

```powershell
uv run streamlit run app.py
```

Streamlit opens the dashboard in your browser. Choose the calculation inputs
in the sidebar and select **Calculate** to generate the analysis.

## Input parameters

| Group | Parameters |
| --- | --- |
| Location | Finnish city, or custom latitude and longitude |
| PV system | System size (kWp), total cost, panel tilt, azimuth, and system losses |
| Economics | Electricity price, self-consumption ratio, export price, price inflation, discount rate, degradation rate, and lifetime |

The default values are intended as a starting point and should be replaced
with project-specific estimates.

## Project structure

```text
pv_payback/
├── app.py           # Streamlit user interface and visualisations
├── pyproject.toml   # Project metadata and dependencies
└── README.md        # Project documentation
```

## Notes

- Results are estimates and depend on the selected location, assumptions, and
	the availability of PVGIS data.
- Self-consumed energy is valued at the retail electricity price. Exported
	energy is valued at the configured export price.
- Future production is reduced using the configured annual degradation rate,
	while electricity prices grow using the configured inflation rate.
- This tool is intended for analysis and planning. Verify financial, technical,
	and installation assumptions before making an investment decision.

## Credits

Built with [`finpv`](https://pypi.org/project/finpv/), Streamlit, and Plotly.
PVGIS data is provided by the European Commission. Developed as part of the
Turva-akku project at Savonia University of Applied Sciences.
