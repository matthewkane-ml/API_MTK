# countries chosen
countries = ["JPN", "DEU", "USA", "MEX", "CAN"]

indicators = {
    "NY.GDP.PCAP.CD": "gdp_per_capita",
    "SP.POP.TOTL":    "total_population",
    "SP.DYN.LE00.IN": "life_expectancy",
}

# ----------------------------------------------------------------------------------------
# This import statement is used for data manipulation
import pandas as pd

# These two import statements are used for plotting the data we get 
import matplotlib.pyplot as plt
import seaborn as sns

# this import statement is helping us connect to SQL
from sqlalchemy import create_engine

# This below is the API part of the import statments "requests" being the main one, and the other two making the API connection more "robust"
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# setting the base URL for the worldbank API
BASE_URL = "https://api.worldbank.org/v2"

# establishing a timeout value - basically saying "give up after 60 seconds if there is an issue with the connection."
TIMEOUT = 60

# setting the parameters of the retry object - basically saying we will try 5 times to make a connection, and then give up. 
# the status_forcelist includes a couple different error codes, so we will retry the connection in the event we get those error codes
retry = Retry(
    total=5,
    connect=5,
    read=5,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)



# specifying the url object - using the BASE_URL defined up above, but including the /country path 
url = f"{BASE_URL}/country"

# establishing parameters for the .get() method we are calling down below - we want our reponse in the form of a json and we want 50 results per page. We also only want the first page right now. 
params = {
    "format": "json",
    "per_page": 50,
    "page": 1
}

# this is the result of the for-loop down below
tables = {}







# this below is the main part of the code


#----------------------------------------------------------------------------------------------

# Instead of doing a request = requests.get() statement to do a single HTTP get request, we open a Session from requests so that we can make multiple requests
# making multiple requests is useful to ensure that the connection is "robust" - eliminating timeout failures, and other things that could go wrong. 
session = requests.Session()

# Basically, we are making adding a condition to the session - including the information from the retry object we defined up above. 
session.mount("https://", HTTPAdapter(max_retries=retry))
session.mount("http://", HTTPAdapter(max_retries=retry))

# doing the first .get() request
response = session.get(url, params=params, timeout=TIMEOUT)

# this is checking to see if we have an error in the .get() request
response.raise_for_status()

# this line is creating the payload variable - which takes the response we get from the .get() request and turns it from a json into a Python object (dict or list, depending)
payload = response.json()

# we are printing the pagination metadata and a sample record to verify the reponse worked
print("Pagination metadata:", payload[0])
print("First country record:", payload[1][0])


# defining a big old function that accepts the country codes, the start year and end year (specified in the project prompt)
# This function fetches all paginated data for a given indicator across all specified countries and years, returning a flat list of raw API records.
def fetch_indicator_data(country_codes, indicator_id, start_year=2010, end_year=2024):
    
    # this line produces a string from all the different country codes in the countries list (countries = ["JPN", "DEU", "USA", "MEX", "CAN"])
    country_path = ";".join(country_codes)

    # the documentation of the API gives you the information on where you need to look to get the relevant data. 
    # In this instance, we are using f-string interpolation, the BASE_URL from above, and the newly created country_path (from the .join() method)
    endpoint = f"{BASE_URL}/country/{country_path}/indicator/{indicator_id}"

    # we start off with page = 1, then we increment using the while loop below
    page = 1

    # create an empty list - this is the thing we will end up returning at the end of the function 
    all_rows = []

    # the real "meat" of this function is this while loop, which "breaks" under the condition that we have looked at all pages 
    while True:

        # redefining the params object with a new dictionary - the first one was just for a test to connect to the API, this one is for the real deal 
        params = {
            "format": "json",
            "date": f"{start_year}:{end_year}",
            "per_page": 50,
            # the "page" value starts at 1 and is incremented by 1 each time the while loop iterates
            "page": page
        }

        # HTTP get request from the same session established earlier, using the new information "endpoint" and "params"
        response = session.get(endpoint, params=params, timeout=TIMEOUT)

        # same thing as the test - we raise an exception if there is a problem getting the HTTP GET request
        response.raise_for_status()

        # we turn that json response data into a more usable form in Python - which is a list or dict, depending
        payload = response.json()

        # the response from the API must be at least length 1 and it has to be a list. 
        if not isinstance(payload, list) or len(payload) == 0:
            raise ValueError(f"Unexpected API response for {indicator_id}: {payload}")

        # Same thing as the test - we are returning the payload[0] a
        metadata = payload[0]

        # So rows contains the actual data from the API request that is not metadata. 
        # If the len of payload is non-negligible and "not NONE", then we add that restult from the GET request into the "rows" item, then add that to all_rows
        rows = payload[1] if len(payload) > 1 and payload[1] is not None else []

        # what's the difference between .extend() and .append()?
        # .append(new) adds the list as a single item → [1, 2, [3, 4]]
        # .extend(new) unpacks it and adds each item individually → [1, 2, 3, 4]
        all_rows.extend(rows)

        # why can't we just get total_pages outside the while loop? Total pages isn't a value that changes...
        total_pages = int(metadata.get("pages", 1))

        if page >= total_pages:

            # This is what actually breaks us out of the "While TRUE" loop 
            break

        # increment the "page" value - so that the "params" dict object, when passed into the .get() request returns a different page. 
        page += 1

    # returns the all_rows object - from each "rows" object, from the payload object, from the response object from the .get() request from the API...
    return all_rows

# we are loopiing for each key-value pair in the indicators dictionary (3 pairs - each one represents a new indicator)
for indicator_id, table_name in indicators.items():

    # we are calling the function we defined up above, that gives us the actual data from the API for all countries. 
    raw_rows = fetch_indicator_data(countries, indicator_id, 2010, 2024)

    # for each element in the raw_rows item, we do a loop
    records = [
    {"country": row["country"]["value"], "year": row["date"], "value": row["value"]}
    for row in raw_rows]

    # creating a dataframe object from the records list
    df = pd.DataFrame(records)

    # this is part of the "data-cleaning" of the data frame ----------------------------------------
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value", "year"]).copy()
    df["year"] = df["year"].astype(int)
    df = df.sort_values(["country", "year"]).reset_index(drop=True)

    # creating a dictionary of dataframe object, one for each indicator
    tables[table_name] = df

print(tables["gdp_per_capita"].head())
# -----------------------------------------------------------------------


### Example 1: Line chart (GDP per capita by country)
sns.set_theme(style="whitegrid")

plt.figure(figsize=(12, 6))
sns.lineplot(data=tables["gdp_per_capita"], x="year", y="value", hue="country", marker="o")
plt.title("GDP per capita (2010-2024)")
plt.xlabel("Year")
plt.ylabel("Current USD")
plt.legend(title="Country", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.show()


### Example 2: Scatter plot (GDP per capita vs Population)
latest_year = 2022

gdp_latest = tables["gdp_per_capita"].query("year == @latest_year").rename(columns={"value": "gdp_per_capita"})
co2_latest = tables["total_population"].query("year == @latest_year").rename(columns={"value": "total_population"})

merged = pd.merge(
    gdp_latest[["country", "gdp_per_capita"]],
    co2_latest[["country", "total_population"]],
    on="country",
    how="inner"
)

plt.figure(figsize=(8, 6))
sns.scatterplot(data=merged, x="gdp_per_capita", y="total_population", hue="country", s=120)
plt.title(f"GDP per capita vs Total Population ({latest_year})")
plt.xlabel("GDP per capita (current USD)")
plt.ylabel("Population")
plt.tight_layout()
plt.show()

## 6. Save to SQL (one table per indicator)
engine = create_engine("sqlite:///world_bank_analysis.db")

for table_name, df in tables.items():
    sql_table_name = f"indicator_{table_name}"
    df.to_sql(sql_table_name, engine, if_exists="replace", index=False)

# Validation example
pd.read_sql("SELECT * FROM indicator_gdp_per_capita LIMIT 5", engine)


# Looking at the produced graphs, we can clearly see that the USA GDP/Capita is the highest of all the five countries selected. 
# We can also see that 