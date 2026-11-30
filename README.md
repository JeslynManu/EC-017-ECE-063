# ECE-063 – Electronics Retail Chain Stock Transfer and Reorder Engine

## 1. Project Overview

The Electronics Retail Chain Stock Transfer and Reorder Engine is a Python-based inventory management system designed to automate stock replenishment across multiple retail branches.

The system analyses current stock levels, identifies shortages and surplus inventory, prioritises branches based on sales performance, allocates stock transfers between branches, and generates supplier reorder recommendations.

The objective is to reduce stock shortages, utilise available surplus inventory efficiently, and support timely replenishment decisions.

## 2. Project Objectives

- Monitor inventory across multiple retail branches.
- Identify stock shortages and surplus quantities.
- Prioritise shortages using Days of Cover.
- Allocate transfers from nearby surplus branches.
- Ensure transfers follow product pack-size requirements.
- Generate supplier reorders for remaining shortages.
- Prevent duplicate supplier orders when an OPEN reorder already exists.
- Generate structured CSV reports for inventory decisions.

## 3. Technologies Used

| Component | Technology |
|---|---|
| Programming language | Python 3 |
| Data storage | CSV files |
| Data processing | Python standard library |
| Automated testing | unittest |
| Version control | Git and GitHub |
| Development environment | Visual Studio Code |

No external Python packages are currently required.

## 4. Project Structure

```text
EC-017-ECE-063/
│
├── data/
│   ├── branches.csv
│   ├── distances.csv
│   ├── sku_master.csv
│   ├── branch_sku_limits.csv
│   ├── stock.csv
│   ├── sales.csv
│   └── reorders.csv
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── data_manager.py
│   ├── replenishment.py
│   ├── reorder_manager.py
│   └── reporting.py
│
├── tests/
│   ├── test_replenishment.py
│   ├── test_workflow.py
│   ├── test_data_validation.py
│   └── test_large_dataset.py
│
├── reports/
│   ├── transfer_report.csv
│   ├── reorder_report.csv
│   └── remaining_needs.csv
│
├── README.md
├── requirements.txt
└── .gitignore
```

## 5. System Workflow

1. Load input data from CSV files.
2. Validate branch, product, stock, sales, distance, and reorder information.
3. Calculate average daily sales using the seven-day sales history.
4. Calculate Days of Cover for each branch-product combination.
5. Identify fast-moving products.
6. Temporarily adjust minimum stock limits for fast movers.
7. Identify stock shortages and surpluses.
8. Prioritise shortages based on Days of Cover.
9. Allocate available surplus stock from other branches.
10. Calculate remaining shortages after transfers.
11. Generate supplier reorder recommendations.
12. Generate CSV reports.

## 6. Business Rules

### Stock Shortages

A branch is classified as having a shortage when:

`Current Stock < Minimum Stock`

The shortage quantity is calculated as:

`Shortage Quantity = Maximum Stock - Current Stock`

### Stock Surplus

A branch is classified as having surplus inventory when:

`Current Stock > Maximum Stock`

Available surplus is calculated as:

`Available Surplus = Current Stock - Maximum Stock`

### Transfer Allocation

- Transfers are allocated from surplus branches to shortage branches.
- The nearest eligible surplus branch is considered first.
- If multiple branches have equal distances, branch ID determines the order.
- A source branch cannot transfer more than its available surplus.
- Transfer quantities must be complete product packs.
- Transfer quantities are rounded down to the nearest full pack.
- A transfer is rejected only when both its value is below ₹500 and its distance exceeds 50 km.

### Days of Cover

Average daily sales are calculated using:

`Average Daily Sales = Total Sales in 7 Days / 7`

Days of Cover is calculated as:

`Days of Cover = Current Stock / Average Daily Sales`

When average daily sales are zero, Days of Cover is treated as infinite.

### Fast-Moving Products

Products with average daily sales greater than 20 units are classified as fast movers.

Their minimum stock requirement is doubled temporarily for that replenishment run.

### Supplier Reorders

- Remaining shortages are converted into supplier reorder quantities.
- Reorder quantities are rounded up to the next complete product pack.
- A new reorder is not generated when an OPEN reorder already exists for the same branch and product.

## 7. Input CSV Files

| File | Purpose |
|---|---|
| branches.csv | Branch details |
| distances.csv | Distances between branches |
| sku_master.csv | Product cost and pack-size information |
| branch_sku_limits.csv | Minimum and maximum stock limits |
| stock.csv | Current stock quantities |
| sales.csv | Historical sales information |
| reorders.csv | Existing supplier reorder records |

## 8. Generated Reports

The system generates three reports in the `reports/` directory.

### transfer_report.csv

Contains stock transfers between branches, including source, destination, product, quantity, distance, and transfer value.

### reorder_report.csv

Contains newly generated supplier reorder recommendations, including branch, product, reorder quantity, and status.

### remaining_needs.csv

Contains the shortage quantities remaining after internal stock transfers.

## 9. Installation and Execution

### Step 1: Clone the repository

```bash
git clone https://github.com/JeslynManu/EC-017-ECE-063.git
```

### Step 2: Navigate to the project folder

```bash
cd EC-017-ECE-063
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Run the application

```bash
python src/main.py
```

The application validates the input data, performs replenishment calculations, and generates the output reports.

## 10. Automated Testing

The project uses Python's built-in `unittest` framework.

Run all automated tests using:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The test suite covers:

- Stock shortage and surplus detection.
- Transfer allocation and prioritisation.
- Product pack-size constraints.
- Supplier reorder generation.
- Existing OPEN reorder handling.
- Data validation and invalid inputs.
- Complete workflow execution.
- Report generation.
- Large dataset testing with 480 branch-product combinations.

**Current testing result: 44 tests passed.**

## 11. Future Enhancements

- Support larger branch and product networks.
- Add an interactive inventory dashboard.
- Integrate a database for persistent inventory storage.
- Add automated scheduled replenishment.
- Improve reporting and inventory visualisation.
- Support additional supplier and logistics constraints.

## 12. Repository

GitHub: https://github.com/JeslynManu/EC-017-ECE-063

---

**Project:** ECE-063 – Electronics Retail Chain Stock Transfer and Reorder Engine  
**Language:** Python 3  
**Testing:** Python unittest  
**Data Format:** CSV