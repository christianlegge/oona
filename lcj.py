import requests
from time import sleep
from bs4 import BeautifulSoup

pages = range(1, 20)


def pageUrl(page):
    return f"https://lights-camera-jackson.com/lights-camera-jackson-photo-gallery-page/page/{page}/"


def getDataFromPhotopage(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text)
    content = soup.find(class_="entry-content")
    ps = content.find_all("p", recursive=False)
    if ps[0].find("a"):
        img = ps[0].find("a")["href"]
    else:
        img = ps[0].find("img")["src"]
    if len(ps) == 1:
        blurb = content.find("div").contents[0]
    else:
        blurb = ps[1].contents[0]
    return (img, blurb)


photopages = []
with open("lcj_withurls.txt", "r") as f:
    lines = f.readlines()
    blogurls = [x.split("\t")[1] for x in lines]

for p in pages:
    with open(f"page{p}.html", "r") as f:
        soup = BeautifulSoup(f.read())
        grid = soup.find(class_="rt-content-loader")
        for div in grid.find_all("div", recursive=False):
            for link in div.find_all("a"):
                if isinstance(link.contents[0], str) and link["href"] not in blogurls:
                    photopages.append(((link.contents[0]), (link["href"])))
    # r = requests.get(pageUrl(p))
    # if r.status_code != 200:
    #    continue
    # soup = BeautifulSoup(r.text)
    # with open(f"page{p}.html", "x") as f:
    #    f.write(r.text)
    # print(f"wrote page {p}")
    # sleep(10)

print(photopages)

# with open("lcjpics.txt", "r") as f:
#    lines = f.readlines()
#    allnames = [x.split("\t")[0] for x in lines]
#    with open("lcj_withurls.txt", "a") as f2:
#        for savedarticle in lines:
#            [name, imageurl, blurb] = savedarticle.split("\t")
#            if len(list(filter(lambda x: x == name, allnames))) == 1:
#                blogurl = list(filter(lambda x: x[0] == name, photopages))[0][1]
#                print(blogurl)
#                f2.write(f"{name}\t{blogurl}\t{imageurl}\t{blurb}\n")


with open("lcj_withurls.txt", "a") as f:
    for name, url in photopages:
        print(f"grabbing data for {name}")
        imageurl, blurb = getDataFromPhotopage(url)
        print(imageurl, blurb)
        f.write(f"{name}\t{url}\t{imageurl}\t{blurb}\n")
        sleep(5)
