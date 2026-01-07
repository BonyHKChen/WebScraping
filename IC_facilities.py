import requests, re
import json
import csv
from bs4 import BeautifulSoup

def getPageContent(url):
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(response.text, features="html.parser")
    # Prints all text that are within <div> with the class `texts`
    return ([i.text for i in soup.find_all(class_="img-side-ublk__main")])

if __name__ == "__main__":
    equipListURL = []
    results = []
    for i in range(1,19):
        # Making a GET request
        r = requests.get(f'https://www.polyu.edu.hk/ic/research-and-project-support/list-of-facilities/?page={i}')
        # check status code for response received
        if r.status_code == 200:
            # Parsing the HTML
            soup = BeautifulSoup(r.content, 'html.parser')
            s = soup.find('a', class_='entry-content')
            project_href = [i['href'] for i in soup.find_all('a', href=True) if i['href'].find("List-of-Facilities") > 0]
            project_href = list(set(project_href))
            equipListURL.extend(project_href)
            equipListURL = list(set(equipListURL))
        else:
            print(f"Error code {r.status_code}")

    # person in charge
    venue_filepath = "./data/venue-in-charge.csv"
    pic_filepath = "./data/contact-info.csv"
    venue = dict()
    with open(venue_filepath, encoding="UTF-8-sig") as file:
        csv_reader = csv.reader(file, delimiter=',')
        for row in csv_reader:
            # venue, id
            venue[row[0].lower()] = row[1].lower()
    pic = dict()
    with open(pic_filepath, encoding="UTF-8-sig") as file:
        csv_reader = csv.reader(file, delimiter=',')
        for row in csv_reader:
            # id, full name, email, link
            pic[str(row[0]).lower()] = [row[1], row[2], row[3]]
    for link in equipListURL:
        url = "https://www.polyu.edu.hk/" + link
        content = getPageContent(url)
        to_remove = ['\n', '\n\n', '\xa0']
        p = re.compile('|'.join(map(re.escape, to_remove))) # escape to handle metachars
        contentPolished = [p.sub(',', s) for s in content]
        pattern = r"Location: (\w+),"
        match = re.search(pattern, contentPolished[0])
        id = None
        if match and match.group(1) != "NA":
            id = venue[match.group(1).lower()].lower()
        print(id)
        if id is not None:
            results.append({
                "facilities_url": url,
                "content": contentPolished,
                "person": pic[id][0],
                "email": pic[id][1],
                "person_url": pic[id][2]
            })
        else:
            results.append({
                "facilities_url": url,
                "content": contentPolished
            })

    # Write results into a JSON file
    with open("equipment-to-book.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

