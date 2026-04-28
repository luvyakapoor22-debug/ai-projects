import mysql
import pandas as pd

# Load data from CSV files
url = "https://drive.google.com/uc?id=1nYaJUVwb9WzDiWlW15rfiIDCELYImx__"
providers = pd.read_csv(url)

print(providers.head())

url = r"C:\Users\Asus\Downloads\receivers_data.csv"
receivers = pd.read_csv(url)

print(receivers.head())

url = r"C:\Users\Asus\Downloads\food_listings_data.csv"
food_listings = pd.read_csv(url)

print(food_listings.head())

url = r"C:\Users\Asus\Downloads\claims_data.csv"
claims = pd.read_csv(url)

print(claims.head())

import mysql.connector
print(mysql.connector.__version__)

# MySQL connection setup
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="hanumanji22",

)
cursor = conn.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS food_system")
print("MySQL database 'food_system' created successfully!")

cursor.execute("use food_system")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS providers (
        Provider_ID INT PRIMARY KEY,
        Name VARCHAR(255),
        Type VARCHAR(100),
        Address TEXT,
        City VARCHAR(100),
        Contact VARCHAR(50)
    )
""")
conn.commit()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS receivers (
        Receiver_ID INT PRIMARY KEY,
        Name VARCHAR(255),
        Type VARCHAR(100),
        City VARCHAR(100),
        Contact VARCHAR(50)
    )
""")
conn.commit()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS food_listings (
        food_ID INT PRIMARY KEY,
        food_name VARCHAR(255),
        quantity VARCHAR(100),
        expiry_date Date,
        Provider_id varchar(100),
        provider_type VARCHAR(100),
        location  VARCHAR(50),
        food_type varchar(250),
        meal_type varchar(300)
    )
    
""")
conn.commit()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS claims(
        Claim_ID INT PRIMARY KEY,
        food_id VARCHAR(255),
        receiver_id VARCHAR(100),
        status VARCHAR(100),
        timestamp VARCHAR(50)
    )
""")
conn.commit()

# Insert data using iterrows()
for index, row in providers.iterrows():
    cursor.execute("""
        INSERT IGNORE INTO providers (Provider_ID, Name, Type, Address, City, Contact)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        row['Provider_ID'],
        row['Name'],
        row['Type'],
        row['Address'],
        row['City'],
        row['Contact']
    ))
    
    conn.commit()


for index, row in receivers.iterrows():
    cursor.execute("""
        INSERT IGNORE INTO receivers (Receiver_ID, Name, Type,  City, Contact)
        VALUES (%s, %s, %s, %s, %s)
    """, 
        (row['Receiver_ID'],
        row['Name'],
        row['Type'],
        row['City'],
        row['Contact']
    ))
    
    conn.commit()

# Convert expiry_date to proper format YYYY-MM-DD 
food_listings['Expiry_Date'] = pd.to_datetime(food_listings['Expiry_Date'], errors='coerce').dt.strftime('%Y-%m-%d')


for index, row in food_listings.iterrows():
    cursor.execute("""
        INSERT IGNORE INTO food_listings 
        (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        row['Food_ID'],
        row['Food_Name'],
        row['Quantity'],
        row['Expiry_Date'],
        row['Provider_ID'],
        row['Provider_Type'],
        row['Location'],
        row['Food_Type'],
        row['Meal_Type']
    ))

    conn.commit()

for index, row in claims.iterrows():
    cursor.execute("""
        INSERT IGNORE INTO claims (Claim_ID, food_id, receiver_id, Status, Timestamp)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        row['Claim_ID'],
        row['Food_ID'],
        row['Receiver_ID'],
        row['Status'],
        row['Timestamp']
    ))

# Commit changes to DB
conn.commit()


# queries 
# 1)How many food providers and receivers are there in each city?

# cursor.execute("""
#     SELECT p.city AS City,
#            COUNT(DISTINCT p.Provider_ID) AS Providers,
#            COUNT(DISTINCT r.Receiver_ID) AS Receivers
#     FROM providers p
#     LEFT JOIN receivers r ON p.city = r.city
#     GROUP BY p.city
# """)

# results = cursor.fetchall()

# df = pd.DataFrame(results, columns=["City", "Providers", "Receivers"])
# print(df.to_string(index=False))

# 2)Which type of food provider (restaurant, grocery store, etc.) contributes the most food?

# cursor.execute("""
#     SELECT p.Type AS Provider_Type,
#            COUNT(f.food_ID) AS Total_Food_Contributions
#     FROM food_listings f
#     JOIN providers p ON f.Provider_id = p.Provider_ID
#     GROUP BY p.Type
#     ORDER BY Total_Food_Contributions DESC
#     LIMIT 1
# """)

# result = cursor.fetchall()
# df = pd.DataFrame(result, columns=["Provider_Type", "Total_Food_Contributions"])
# print(df.to_string(index=False))

# 3)What is the contact information of food providers in a specific city?
# city_name = input("Enter city name: ")

# cursor.execute("""
#     SELECT Name, Type, Contact
#     FROM providers
#     WHERE City = %s
# """, (city_name,))

# result = cursor.fetchall()

# if result:
#     df = pd.DataFrame(result, columns=["Provider_Name", "Provider_Type", "Contact"])
#     print("\nFood Providers in", city_name)
#     print(df.to_string(index=False))
# else:
#     print(f"\nNo food providers found in {city_name}")

# 4) Which receivers have claimed the most food?
# cursor.execute("""
#     SELECT r.Name AS Receiver_Name, r.City, COUNT(c.Claim_ID) AS Total_Claims
#     FROM claims c
#     JOIN receivers r ON c.receiver_id = r.Receiver_ID
#     GROUP BY r.Receiver_ID, r.Name, r.City
#     ORDER BY Total_Claims DESC
# """)

# result = cursor.fetchall()

# # Display neatly using pandas
# df = pd.DataFrame(result, columns=["Receiver_Name", "City", "Total_Claims"])
# print("\nReceivers who claimed the most food:")
# print(df.to_string(index=False))

# 5) What is the total quantity of food available from all providers?
# cursor.execute("""
#     SELECT SUM(CAST(quantity AS UNSIGNED)) AS Total_Quantity
#     FROM food_listings
# """)

# result = cursor.fetchone()

# print("\nTotal quantity of food available from all providers:", result[0])

# 6)Which city has the highest number of food listings?

# cursor.execute("""
#     SELECT location AS city, COUNT(*) AS total_listings
#     FROM food_listings
#     GROUP BY location
#     ORDER BY total_listings DESC
#     LIMIT 1
# """)

# result = cursor.fetchone()

# print("\nCity with the highest number of food listings:")
# print("City:", result[0], "| Total Listings:", result[1])

# 7)What are the most commonly available food types?
# cursor.execute("""
#     SELECT food_type, COUNT(*) AS total_count
#     FROM food_listings
#     GROUP BY food_type
#     ORDER BY total_count DESC
#     LIMIT 5
# """)

# results = cursor.fetchall()

# print("\nMost Commonly Available Food Types:")
# for row in results:
#     print("Food Type:", row[0], "| Count:", row[1])

# 8)How many food claims have been made for each food item?
# cursor.execute("""
#     SELECT f.food_name, COUNT(c.claim_ID) AS total_claims
#     FROM claims c
#     JOIN food_listings f ON c.food_id = f.food_ID
#     GROUP BY f.food_name
#     ORDER BY total_claims DESC
# """)

# results = cursor.fetchall()

# print("\nFood Claims by Item:")
# for row in results:
#     print("Food Item:", row[0], "| Claims:", row[1])

# 9)Which provider has had the highest number of successful food claims?
# cursor.execute("""
#     SELECT p.name AS provider_name, COUNT(c.claim_ID) AS successful_claims
#     FROM claims c
#     JOIN food_listings f ON c.food_id = f.food_ID
#     JOIN providers p ON f.Provider_id = p.Provider_ID
#     WHERE c.status = 'successful'
#     GROUP BY p.name
#     ORDER BY successful_claims DESC
#     LIMIT 1
# """)

# result = cursor.fetchone()

# if result:
#     print("\nProvider with the Highest Successful Claims:")
#     print("Provider:", result[0], "| Successful Claims:", result[1])
# else:
#     print("\n No successful claims found in the database.")

# 10) What percentage of food claims are completed vs. pending vs. canceled?

# cursor.execute("""
#     SELECT status, 
#            COUNT(*) AS count,
#            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS percentage
#     FROM claims
#     GROUP BY status
# """)

# results = cursor.fetchall()

# print("\nPercentage of Claims by Status:")
# if results:
#     for row in results:
#         print(f"Status: {row[0]} | Count: {row[1]} | Percentage: {row[2]}%")
# else:
#     print(" No claims found in the database.")

# 11) What is the average quantity of food claimed per receiver?

# cursor.execute("""
#     SELECT c.receiver_id,
#            AVG(CAST(f.quantity AS UNSIGNED)) AS avg_quantity
#     FROM claims c
#     JOIN food_listings f ON c.food_id = f.food_ID
#     WHERE c.status = 'successful'
#     GROUP BY c.receiver_id
# """)

# results = cursor.fetchall()

# print("\nAverage Quantity of Food Claimed per Receiver:")
# if results:
#     for row in results:
#         print(f"Receiver ID: {row[0]} | Avg Quantity: {row[1]}")
# else:
#     print(" No successful claims found.")

# 12) Which meal type (breakfast, lunch, dinner, snacks) is claimed the most?

# cursor.execute("""
#     SELECT f.meal_type, COUNT(c.claim_id) AS total_claims
#     FROM claims c
#     JOIN food_listings f ON c.food_id = f.food_ID
#     WHERE c.status = 'successful'
#     GROUP BY f.meal_type
#     ORDER BY total_claims DESC
#     LIMIT 1
# """)

# result = cursor.fetchone()

# print("\nMost Claimed Meal Type:")
# if result:
#     print(f"Meal Type: {result[0]} | Claims: {result[1]}")
# else:
#     print(" No successful claims found.")

# 13) What is the total quantity of food donated by each provider?

# cursor.execute("""
#     SELECT p.Name, SUM(CAST(f.quantity AS UNSIGNED)) AS total_quantity
#     FROM food_listings f
#     JOIN providers p ON f.Provider_id = p.Provider_ID
#     GROUP BY p.Name
#     ORDER BY total_quantity DESC
# """)

# results = cursor.fetchall()

# print("\nTotal Quantity of Food Donated by Each Provider:")
# for row in results:
#     print(f"Provider: {row[0]} | Total Quantity Donated: {row[1]}")

import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

import streamlit as st
import sqlite3
import pandas as pd

st.title("Local Food Wastage Management System")
st.caption("Match surplus food with people who need it — fast.")
st.sidebar.subheader("Login / Register")
st.sidebar.subheader("Login / Register")

# Use sidebar form with unique key
with st.sidebar.form("login_form_sidebar"):  
    name = st.text_input("Your name")
    email = st.text_input("Email (used as ID)")
    role = st.selectbox("Role", ["donor", "seeker", "admin"], index=0)
    org = st.text_input("Organisation (optional)")
    phone = st.text_input("Phone (optional)")
    city = st.text_input("City")

    submit = st.form_submit_button("Sign in")

if submit:
    if not name or not email:
        st.warning("Please provide both name and email.")
    else:
        user_id = upsert_user(name, email, role, org, phone, city)
        st.session_state["user"] = {
            "id": user_id,
            "name": name,
            "email": email,
            "role": role,
            "org": org,
            "phone": phone,
            "city": city,
        }
        st.sidebar.success(f"Signed in as {name} ({role})")
st.subheader("Browse Available Food")

# Create 4 filter columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    city = st.text_input("Filter by city")

with col2:
    category = st.selectbox("Category", ["", "veg", "non-veg"], index=0)

with col3:
    donor_type = st.selectbox(
        "Donor type",
        ["", "donor"],
        index=0,
        help="Donor role is always 'donor' now, kept for future multi-role donors"
    )

with col4:
    before = st.date_input("Pickup before (date)", value=None)

# Convert to datetime if selected
before_dt = None
if before:
    before_dt = datetime.combine(before, datetime.max.time())

# Fetch filtered listings
def fetch_listings(only_available=True, city=None, category=None, donor_type=None, before_dt=None):
    query = """
        SELECT f.food_ID, f.food_name, f.quantity, f.expiry_date, 
               f.provider_type, f.location, f.food_type, f.meal_type, p.Name AS provider_name
        FROM food_listings f
        JOIN providers p ON f.Provider_id = p.Provider_ID
        WHERE 1=1
    """
    params = []

    # Apply filters dynamically
    if only_available:
        query += " AND f.expiry_date >= CURDATE()"
    if city:
        query += " AND f.location = %s"
        params.append(city)
    if category:
        query += " AND f.food_type = %s"
        params.append(category)
    if donor_type:
        query += " AND f.provider_type = %s"
        params.append(donor_type)
    if before_dt:
        query += " AND f.expiry_date <= %s"
        params.append(before_dt)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    # Convert to DataFrame
    import pandas as pd
    df = pd.DataFrame(rows, columns=[
        "food_ID", "food_name", "quantity", "expiry_date", 
        "provider_type", "location", "food_type", "meal_type", "provider_name"
    ])
    return df
df = fetch_listings(
    True,
    city or None,
    category or None,
    donor_type or None,
    before_dt
)


# Show results
if df is not None and not df.empty:
    st.dataframe(df)
else:
    st.info("No listings found with the selected filters.")
        
