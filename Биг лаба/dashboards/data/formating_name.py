import pandas as pd

df = pd.read_csv('Sirena-export-fixed.csv')


def format_name(name):
    if pd.isna(name):
        return name

    parts = name.split()

    if len(parts) == 3:
        return f"{parts[1]} {parts[0]}"

    return name


df['PaxName'] = df['PaxName'].apply(format_name)

df.to_csv('Sirena-export-fixed_modified.csv', index=False)

print("Примеры преобразования:")
sample_names = [
    "OZEROY ILDAR DANILLOVICH",
    "KOLOSOV SAMIR TAMERLANOVICH",
    "IGNATOVA SNEZHANA KONSTANTINOVNA",
    "ZHAROV PLATON ALBERTOVICH",
    "NIKOLSKII NIKOLAI IGOREVICH"
]

for original in sample_names:
    processed = format_name(original)
    print(f"{original} -> {processed}")