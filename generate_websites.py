import pandas as pd
from jinja2 import Template
import os

# 1. Excel File / CSV Load Karo
# (Maine clean kiya hua CSV use kiya hai taaki sahi numbers use ho sake)
df = pd.read_csv("Cleaned_Bakeries_Contacts.csv")

# 2. Tera HTML Template (Maine placeholders {{ }} add kar diye hain)
with open("template.html", "r", encoding="utf-8") as f:
    html_layout = f.read()

template = Template(html_layout)

# 3. Output Folder
output_dir = "bakery_websites"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print("🚀 Starting Website Generation...")

for index, row in df.iterrows():
    name = str(row['Business Name'])
    # CSV mein clean kiye gaye number ka column name 'WhatsApp/SMS Number' hai
    phone = str(row.get('WhatsApp/SMS Number', ''))
    address = str(row.get('Address', 'Rajasthan'))

    # File name safe banane ke liye spaces hatao aur valid characters rakho
    safe_name = "".join(x for x in name if x.isalnum())
    if not safe_name:
        safe_name = f"bakery_{index}"
    
    # HTML Render (Data injection)
    final_html = template.render(
        name=name,
        phone=phone,
        address=address
    )
    
    # Save file
    with open(f"{output_dir}/{safe_name}.html", "w", encoding="utf-8") as f:
        f.write(final_html)

print(f"✅ Done! {len(df)} websites generated in /{output_dir} folder.")
