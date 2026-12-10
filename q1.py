import pandas as pd
import numpy as np

df = pd.read_csv("StudentPerformanceFactors.csv")

print("\nFirst 10 Rows:\n")
print(df.head(10))

print("\nDataset Information:\n")
df.info()

print("\nSum of Null Values:\n")
print(df.isnull().sum())

for col in df.columns:
    if df[col].dtype == "object":
        df[col] = df[col].fillna(df[col].mode()[0])
    else:
        df[col] = df[col].fillna(df[col].median())

print("\nSum of Null Values After Handling:\n")
print(df.isnull().sum())

scores = df["Exam_Score"].to_numpy()
print("Mean:", np.mean(scores))
print("Median:", np.median(scores))
print("Standard Deviation:", np.std(scores))

df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)

df["Performance_Category"] = "Needs Improvement"
df.loc[df["Exam_Score"] >= 60, "Performance_Category"] = "Good"
df.loc[df["Exam_Score"] >= 80, "Performance_Category"] = "Excellent"

print("\nFirst 10 Rows:\n")
print(df[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10))