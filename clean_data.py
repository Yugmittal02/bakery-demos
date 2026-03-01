import pandas as pd
import glob
import os
import re

# Find the latest Rajasthan_Bakeries CSV file
list_of_files = glob.glob('Rajasthan_Bakeries_*.csv')
if not list_of_files:
    print("Koi data file nahi mili.")
    exit()

latest_file = max(list_of_files, key=os.path.getctime)
print(f"File process ho rahi hai: {latest_file}")

# Read the data
df = pd.read_csv(latest_file)

# 1. Un dukano ko nikal dein jinka "Phone Number" N/A hai
df = df.dropna(subset=['Phone Number'])
df = df[df['Phone Number'] != 'N/A']

# 2. Number cleaning ka function (taaki aap sidha WhatsApp ya SMS bhej sakein)
def clean_phone(text):
    if pd.isna(text): return ""
    # Sirf numbers ko rakhein
    num = re.sub(r'\D', '', str(text))
    
    # Agar number 91 se start horaha aur 12 digits ka hai, toh starting ka '91' hata ke 10 digit ka bana lo
    if len(num) > 10 and num.startswith('91'):
        num = num[-10:]
    return num

df['WhatsApp/SMS Number'] = df['Phone Number'].apply(clean_phone)

# Un numbers ko filter karein jo invalid the
df = df[df['WhatsApp/SMS Number'].str.len() >= 10]

# 3. Priority ke hisab se sort karein - taaki aapko "High" target sabse upar milein
priority_map = {"High (Very Good Target)": 1, "Medium": 2, "Low": 3, "N/A": 4}
if 'Need_Website_Priority' in df.columns:
    df['Sort_Order'] = df['Need_Website_Priority'].map(priority_map).fillna(4)
    # Rank them by priority first, then by the highest number of reviews
    df = df.sort_values(by=['Sort_Order', 'Reviews'], ascending=[True, False]).drop(columns=['Sort_Order'])

# Set proper layout priorities
cols = ['Business Name', 'WhatsApp/SMS Number', 'Need_Website_Priority', 'Rating', 'Reviews', 'Address', 'Category']
final_df = df[[c for c in cols if c in df.columns]]

# 4. Save to a new CLEANED CSV
output_filename = "Cleaned_Bakeries_Contacts.csv"
final_df.to_csv(output_filename, index=False)
print(f"SUCCESS: Data clean hochuka hai! Total usable contacts ab {len(final_df)} bache hain.")
os.startfile(output_filename)