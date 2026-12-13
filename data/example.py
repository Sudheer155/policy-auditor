
import pandas as pd
import numpy as np

print("Policy Compliance Auditor")

expenses = [3000, 4500, 7200, 2000, 9000]

average = np.mean(expenses)

print("Average expense:", average)

df = pd.DataFrame({
    "amount": expenses
})

print("\nExpense Data:")
print(df)

print("\nExpenses above 5000:")
print(df[df["amount"] > 5000])
