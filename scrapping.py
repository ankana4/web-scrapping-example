import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
import csv

client = MongoClient('mongodb://localhost:27017/')
db = client["quotesdb"]
collections = db["quotes"]

csv_file = open("quotes.csv", "w", newline="", encoding="utf-8")
csv_writer = csv.writer(csv_file)

csv_writer.writerow(["quote", "author", "tags"])


base_url = "https://quotes.toscrape.com"
url = "/"
while url:
    print("Scraping: ", base_url+url)

    response = requests.get(base_url+url)
    print("response ", response.text)
    soup = BeautifulSoup(response.text, "html.parser")

    quote_elements = soup.find_all("span", class_="text")
    author_elements = soup.find_all("small", class_="author")
    tag_element = soup.find_all("div", class_='tags')


    for q, a, tags in zip(quote_elements, author_elements, tag_element):
        quote_text = q.text
        author_name = a.text
        tag_list = [tag.text for tag in tags.find_all("a", class_="tag")]
        
        data = {
            "quote": quote_text,
            "author": author_name,
            "tags": tag_list
        }
        if not collections.find_one({"quote": quote_text}):
            collections.insert_one(data)
        csv_writer.writerow([quote_text, author_name, ",".join(tag_list)])    
    next_btn = soup.find("li", class_="next")
    if next_btn:
        url = next_btn.find("a")["href"]
    else:
        url = None  
csv_file.close()        
print("Quotes and data are saved successfuly on MongoDB")    
    