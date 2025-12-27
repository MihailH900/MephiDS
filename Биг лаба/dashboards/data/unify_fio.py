import pandas as pd

df = pd.read_csv('frequencyFlyerForum.csv')

def combine_name(first_name, last_name):
    if pd.isna(first_name) and pd.isna(last_name):
        return None
    elif pd.isna(first_name):
        return last_name
    elif pd.isna(last_name):
        return first_name
    else:
        return f"{first_name} {last_name}"

df['PassengerName'] = df.apply(lambda row: combine_name(row['First name'], row['Last name']), axis=1)

df = df.drop(['First name', 'Last name'], axis=1)

cols = df.columns.tolist()
cols = ['PassengerName'] + [col for col in cols if col != 'PassengerName']
df = df[cols]

df.to_csv('frequencyFlyerForum_modified.csv', index=False)
