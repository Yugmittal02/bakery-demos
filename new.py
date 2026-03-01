import requests
import pandas as pd
import time
import os
import matplotlib.pyplot as plt
import seaborn as sns

# --- CONFIGURATION ---
API_KEY = "32c46cc94273c6bb38b094d0601e4a18b7bfba7dab0619febde78bae75e8b9a8" # SerpApi.com
# Rajasthan ke saare major districts aur unke aas-paas cover karne ke liye list
districts = [
    "Jaipur", "Jodhpur", "Udaipur", "Bikaner", "Kota", "Ajmer", 
    "Alwar", "Bhilwara", "Bharatpur", "Sikar", "Pali", "Sri Ganganagar", 
    "Barmer", "Chittorgarh", "Tonk", "Hanumangarh", "Dholpur", "Sawai Madhopur", 
    "Churu", "Baran", "Nagaur", "Bundi", "Jhunjhunu", "Jaisalmer", "Dausa",
    "Banswara", "Dungarpur", "Jalore", "Jhalawar", "Karauli", "Pratapgarh", 
    "Rajsamand", "Sirohi", "Beawar", "Kishangarh", "Phalodi", "Deeg"
]

SEARCH_QUERIES = [f"bakery and cake shops in {d}, Rajasthan" for d in districts]
TOTAL_PAGES = 3  # Har district se deep data nikalne ke liye

def get_msme_data():
    all_vendors = []
    seen_names = set() # Duplicate check karne ke liye

    for query in SEARCH_QUERIES:
        print(f"\nSTARTING SEARCH FOR: {query}")
        
        for page in range(TOTAL_PAGES):
            start_offset = page * 20
            # Maps API request
            url = f"https://serpapi.com/search.json?engine=google_maps&q={query}&start={start_offset}&api_key={API_KEY}"
            
            try:
                response = requests.get(url)
                data = response.json()
                
                if 'error' in data:
                    print(f"API ERROR: {data['error']}")
                    if "credit" in data['error'].lower() or "limit" in data['error'].lower() or "searches" in data['error'].lower():
                        print("API Limit cross ho gayi. Ab tak ka data save kar rahe hain...")
                        return all_vendors

                results = data.get('local_results', [])
                if not results:
                    break

                for item in results:
                    # Filter: Only shops that DO NOT have a website
                    website = item.get('website')
                    
                    if website:  
                        continue # Agar website hai to list me include nahi karenge
                        
                    name = item.get('title')
                    if name in seen_names:
                        continue # Pehle scrap kar chuke hain toh dobara nahi karenge
                    seen_names.add(name)
                        
                    vendor = {
                        "Business Name": name,
                        "Phone Number": item.get('phone', 'N/A'),
                        "Address": item.get('address', 'N/A'),
                        "Rating": item.get('rating', 0),
                        "Reviews": item.get('reviews', 0),
                        "Category": item.get('type', 'Bakery'),
                        "Need_Website_Priority": "N/A" # Nayee field website jarurat ke liye
                    }
                    
                    # Logic: Website ki sabse zyada zarurat kisko hai?
                    # Agar dukan ki rating bhut achchhi hai (matlab log usko pasand karte hain) 
                    # aur reviews zyada hain (matlab log aa rahe hain)
                    # To unhein online expand karne ki sabse zyada zarurat/potential hai!

                    if vendor["Reviews"] > 50 and vendor["Rating"] > 4.0:
                        vendor["Need_Website_Priority"] = "High (Very Good Target)"
                    elif vendor["Reviews"] > 10:
                        vendor["Need_Website_Priority"] = "Medium"
                    else:
                        vendor["Need_Website_Priority"] = "Low"

                    all_vendors.append(vendor)
                
                print(f"  -> Page {page+1} done ({len(results)} shops checked)")
                time.sleep(1) 

            except Exception as e:
                print(f"ERROR: On page {page+1} for {query}: {e}")
                break

    return all_vendors

# --- RUN AND SAVE ---
data_list = get_msme_data()
if data_list:
    df = pd.DataFrame(data_list)
    timestamp = time.strftime("%H%M%S")
    filename = f"Rajasthan_Bakeries_{timestamp}.csv"
    try:
        df.to_csv(filename, index=False)
        print(f"\nMISSION SUCCESS: {len(data_list)} vendors saved in {filename}")
        os.startfile(filename) # Ye line direct file open kar degi Windows par
        
        # --- DATA VISUALIZATION ---
        print("\nGenerating charts...")
        plt.figure(figsize=(10, 6))
        
        # Chart 1: Priority Distribution
        sns.countplot(data=df, x='Need_Website_Priority', palette='viridis')
        plt.title('Website Need Priority among Bakeries without Website')
        plt.xlabel('Priority Level')
        plt.ylabel('Number of Bakeries')
        
        # Adding labels on top of bars
        ax = plt.gca()
        for p in ax.patches:
            ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='center', xytext=(0, 9), textcoords='offset points')
                
        plt.tight_layout()
        chart_filename = f"Priority_Chart_{timestamp}.png"
        plt.savefig(chart_filename)
        print(f"Chart saved as {chart_filename}")
        os.startfile(chart_filename) # Open the chart automatically
        
    except PermissionError:
        print("\nERROR: Please close the CSV file if it is open in Excel and try again.")
    
    # Ye line nikal ke data direct terminal me dikhayegi
    print("\n" + "="*50)
    print("                SCORED VENDORS DATA                ")
    print("="*50)
    print(df[['Business Name', 'Phone Number', 'Rating']].to_string())
    print("="*50)
else:
    print("FAILED: No data found.")

    