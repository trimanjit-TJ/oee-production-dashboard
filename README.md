# OEE Production Dashboard

A Python-based Overall Equipment Effectiveness (OEE) calculator and visualization tool for manufacturing production analysis.

Built to demonstrate practical application of manufacturing KPIs, Lean Six Sigma loss analysis, and data-driven process improvement methodology.

---

## What is OEE?

**OEE = Availability × Performance × Quality**

| Component | Measures | World Class Target |
|---|---|---|
| Availability | Unplanned downtime losses | ≥ 90% |
| Performance | Speed/cycle time losses | ≥ 95% |
| Quality | Defect and rework losses | ≥ 99% |
| **OEE** | **Overall effectiveness** | **≥ 85%** |

An OEE of 85%+ is considered world-class in discrete manufacturing.

---

## Features

- Simulates realistic 5-day, 3-shift production dataset
- Calculates OEE and all three components per shift
- Identifies largest loss category automatically
- Generates root cause action recommendations (5 Whys, SPC, Time Study)
- Exports shift data to CSV for further analysis
- Produces a 6-panel dashboard visualization including:
  - KPI summary cards
  - OEE trend by shift
  - Loss waterfall breakdown
  - Daily OEE average
  - Defect rate trend
  - OEE component comparison

---

## Dashboard Preview

![OEE Dashboard](oee_dashboard.png)

---

## How to Run

```bash
# Clone the repo
git clone https://github.com/trimanjit/oee-dashboard.git
cd oee-dashboard

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
python oee_calculator.py
```

Output:
- `oee_dashboard.png` — full 6-panel dashboard
- `oee_data.csv` — raw shift-level data export
- Terminal summary report with root cause priority

---

## Requirements

```
numpy
pandas
matplotlib
```

Install with: `pip install -r requirements.txt`

---

## Configuration

Edit the configuration block at the top of `oee_calculator.py` to customize:

```python
DAYS = 5                        # Number of production days
SHIFTS_PER_DAY = 3              # Shifts per day
PLANNED_PRODUCTION_TIME = 480   # Minutes per shift
IDEAL_CYCLE_TIME = 0.5          # Minutes per unit
MACHINE_NAME = "CNC Assembly Line — Station 3"
```

---

## Engineering Context

This project applies core Lean Six Sigma manufacturing concepts:

- **OEE** as the primary production health metric
- **Loss waterfall analysis** to prioritize improvement efforts (Availability → Performance → Quality)
- **Root cause prioritization** aligned with DMAIC methodology
- **SPC / time study recommendations** based on dominant loss type
- **Shift-level trend analysis** to identify pattern-based inefficiencies

These methods were applied during manufacturing co-op experience at Matthews International and Kyocera Senco Brands.

---

## Author

**Trimanjit**
B.S. Mechanical Engineering — University of Cincinnati (May 2026)
Manufacturing & Process Engineering | Lean Six Sigma | SolidWorks | MATLAB

[LinkedIn](https://linkedin.com/in/trimanjit)
