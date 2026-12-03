# Software Job Market & Skill Analyzer

A desktop application built with **Python + Tkinter** for the Visual Programming term project.
It collects live software job listings from the web, shows them in a searchable table, and
visualizes which technologies are most in demand.

## Features

- **Live job fetching** – scrapes [python.org/jobs](https://www.python.org/jobs/) and the
  [Arbeitnow](https://www.arbeitnow.com/) job board API.
- **CSV import / export** – load a saved CSV (e.g. `sample_jobs.csv`) or export the filtered list.
- **Automatic parsing** – detects each job's level (Intern / Junior / Mid-Level / Senior),
  required skills (Python, SQL, Docker, AWS, AI, …) and salary when it is given.
- **Search & filter** – search by skill, city or title and filter by level.
- **Sortable table** – click any column header to sort (A–Z / Z–A, salary numerically).
- **Charts (matplotlib)**
  - *Market Overview*: top 10 requested technologies and top locations.
  - *Companion Skills*: which skills appear most often together with a selected technology.

## Project Structure

```
visual_odev/
├── gui.py            # Tkinter interface (main entry point)
├── webscrap.py       # Job model + JobScraper (requests + BeautifulSoup)
├── visualizer.py     # JobVisualizer – charts with pandas + matplotlib
├── sample_jobs.csv   # Sample data to try the app offline
├── requirements.txt  # Python dependencies
└── raporlar/         # Project reports
```

## Installation

Python 3.9+ is recommended. Tkinter comes with most Python installations.

```bash
git clone https://github.com/BerkCpro/visual_odev.git
cd visual_odev
pip install -r requirements.txt
```

## Usage

```bash
python gui.py
```

1. Click **Fetch Live Jobs** (needs internet) or **Load CSV** and choose `sample_jobs.csv`.
2. Type a keyword and/or choose a level, then click **Filter** (**Reset** shows all again).
3. Click a column header to sort the table.
4. Click **Market Overview Graph**, or pick a technology and click **Companion Skills Graph**.
5. Click **Export to CSV** to save the filtered jobs. **Clear All** resets everything.

You can also run the charts without the GUI:

```bash
python visualizer.py
```

## Technologies

| Library | Purpose |
|---------|---------|
| `tkinter` / `ttk` | Graphical user interface |
| `requests` | HTTP requests to job sites |
| `beautifulsoup4` | HTML parsing |
| `pandas` | Data processing |
| `matplotlib` | Charts |
| `csv`, `re` | File handling and text parsing |

## Team

- Berk ([@BerkCpro](https://github.com/BerkCpro))
- Miray Şahin ([@miiiray](https://github.com/miiiray))
- Enes Meric Tükenmez ([@enismero](https://github.com/enismero))
