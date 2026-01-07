import requests, re
import json
from bs4 import BeautifulSoup

def getPageContent(url):
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(response.text, features="html.parser")
    # Prints all text that are within <div> with the class `texts`
    id = [i.text for i in soup.find_all(class_="na-top__title theme-color-text")]
    content = [i.text for i in soup.find_all(class_="container static-content color-set--red")]
    return id + content

if __name__ == "__main__":
    equipListURL = []
    results = []
    for i in range(1,16):
        # Making a GET request
        r = requests.get(f'https://www.polyu.edu.hk/ic/research-and-project-support/list-of-project-bases/?&page={i}')
        # check status code for response received
        if r.status_code == 200:
            # Parsing the HTML
            soup = BeautifulSoup(r.content, 'html.parser')
            s = soup.find('a', class_='entry-content')
            project_href = [i['href'] for i in soup.find_all('a', href=True) if i['href'].find("List-of-Project-Bases") > 0]
            project_href = list(set(project_href))
            equipListURL.extend(project_href)
            equipListURL = list(set(equipListURL))
        else:
            print(f"Error code {r.status_code}")

    for link in equipListURL:
        url = "https://www.polyu.edu.hk" + link
        content = getPageContent(url)
        to_remove = ['\n', '\n\n', '\xa0']
        p = re.compile('|'.join(map(re.escape, to_remove))) # escape to handle metachars
        contentPolished = [p.sub(',', s) for s in content]
        results.append({
            "link": url,
            "content": contentPolished
        })

    # Write results into a JSON file
    with open("projectbase-to-book.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

