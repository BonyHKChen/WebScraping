import requests, re
from bs4 import BeautifulSoup

def getPageContent(url):
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(response.text, features="html.parser")
    # Prints all text that are within <div> with the class `texts`
    return ([i.text for i in soup.find_all(class_="collapse-wrap")])

def split_into_sentences(text):
    text = text.strip()
    text = re.sub(r'[\n\r]+', ' ', text)
    parts = re.split(r'(?i)(?=Q[:.])', text)
    sentences = [part.strip().replace('\n', ' ').replace('\r', ' ') for part in parts if part.strip()]
    return sentences

if __name__ == "__main__":
    url = 'https://www.polyu.edu.hk/ic/research-and-project-support/facilities-booking-faq/'
    content = getPageContent(url)
    contentPolished = split_into_sentences(content[0])
    for s in contentPolished:
        print(s)
