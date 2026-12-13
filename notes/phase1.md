# Phase 1 – Data Generation and Rule-Based Checking

## 1. How the Data Was Generated

- We used Python to generate synthetic (fake) employee expense records.
- The random library generates employee names, cities, expense amounts and dates.
- Pandas is used to convert the generated records into a DataFrame.
- We created normal claims, borderline claims and intentionally planted violations.
- The generated expense records are stored in `expenses.csv`.
- Random seed 42 ensures reproducible data generation.

## 2. What Is the Answer Sheet?

- The answer sheet contains the correct details of intentionally planted violations.
- It stores the claim ID, violated policy clause and violation type.
- It acts as the ground truth for testing our checker.
- We compare the checker's output with the answer sheet.
- This helps us identify correctly detected violations, missed violations and false alarms.
- It is stored separately as `answer_sheet.csv`.

## 3. What Is IQR?

- IQR stands for Interquartile Range.
- It measures the spread of the middle 50% of data.
- It is calculated by subtracting Q1 from Q3.
- Formula: IQR = Q3 - Q1.
- Values above Q3 + 1.5 × IQR or below Q1 - 1.5 × IQR are identified as potential outliers.
- In our project, IQR helps identify unusual spending amounts within each expense category.

## 4. What Does the Checker Do?

- The checker is a Python-based rule engine that verifies employee claims against company expense policies.
- Each function checks a specific policy rule, such as hotel limits, meal limits and approval requirements.
- It detects late submissions, weekend expenses without justification and duplicate claims.
- It uses Pandas to process expense records and generate violation reports.
- Outlier detection provides separate warnings for unusual spending.
- Finally, precision, recall and F1-score are calculated by comparing the results with the answer sheet.
