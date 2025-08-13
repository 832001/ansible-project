import json, csv, os
import mysql.connector

input_dir = "/opt/inventory_output"
summary_csv = "/opt/inventory_output/system_summary.csv"
apps_csv = "/opt/inventory_output/installed_apps.csv"

system_data = []
apps_data = []

for file in os.listdir(input_dir):
    if file.endswith(".json"):
        with open(os.path.join(input_dir, file)) as f:
            data = json.load(f)
            system_data.append(data["System"])
            apps_data.extend(data["Apps"])

# Save system summary
with open(summary_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=system_data[0].keys())
    writer.writeheader()
    writer.writerows(system_data)

# Save apps data
with open(apps_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=apps_data[0].keys())
    writer.writeheader()
    writer.writerows(apps_data)

print("CSV files created.")

# Optional: Insert into MariaDB
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mohamed111111",
    database="winrm"
)
cursor = conn.cursor()

# Insert into system_summary
for row in system_data:
    cursor.execute("""
        INSERT INTO user_inventory.system_summary 
        (ComputerName, IPAddress, OS, UptimeDays, MemoryGB, LogicalProcessors, DiskSizeGB, FreeSpaceGB)
        VALUES (%(ComputerName)s, %(IPAddress)s, %(OS)s, %(UptimeDays)s, %(MemoryGB)s, %(LogicalProcessors)s, %(DiskSizeGB)s, %(FreeSpaceGB)s)
    """, row)

# Insert into installed_apps
for app in apps_data:
    cursor.execute("""
        INSERT INTO user_inventory.installed_apps 
        (ComputerName, IPAddress, DisplayName, DisplayVersion, Publisher, InstallDate)
        VALUES (%(ComputerName)s, %(IPAddress)s, %(DisplayName)s, %(DisplayVersion)s, %(Publisher)s, %(InstallDate)s)
    """, app)

conn.commit()
cursor.close()
conn.close()

print("Data inserted into MariaDB.")
