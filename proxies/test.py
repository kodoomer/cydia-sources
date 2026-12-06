import requests

with open("all.txt", "r") as file:
    proxies = file.read().splitlines()
with open("broken.txt", "r") as file:
    broken = file.read().splitlines()
with open("working.txt", "r") as file:
    working = file.read().splitlines()
    
def broken_add(i):
    with open('broken.txt', 'a') as f:
        f.write(i + '\n')
    
for n, i in enumerate(proxies):
    if i in broken or i in working:
        continue
    print(n, '/', len(proxies))
    try:
        r = requests.get('https://apt.saurik.com', proxies={'https': i, 'http': i}, timeout=1)
    except requests.RequestException:
        broken_add(i)
        continue
    if r.status_code != 200:
        broken_add(i)
        continue
    print(i, 'work')
    with open("working.txt", 'a') as file:
        file.write(i + '\n')
        