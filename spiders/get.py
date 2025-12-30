import requests
import json
import random
import time
import time
import bs4

iplist = []  # 提取ip池

with open("ipdaili.txt") as f:
    iplist = f.readlines()

def getip():  # 随机ip
    proxy = iplist[random.randint(0, len(iplist) - 1)]
    proxy = proxy.replace("\n", "")
    proxies = {
        'http': 'http://' + str(proxy)
    }
    return proxies

# def getip():
#     """
#     从 ip:port 列表中随机返回一个 requests 可用的 proxies
#     """
#     proxy = random.choice(iplist)
#     return {
#         "http": f"http://{proxy}",
#         "https": f"http://{proxy}"
#     }

headers = [
    {
        'User-Agent': 'Mozilla/5.0 (X11; U; Linux x86_64; zh-CN; rv:1.9.2.10) Gecko/20100922 Ubuntu/10.10 (maverick) Firefox/3.6.10'
    },
    {
        'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36 OPR/26.0.1656.60'
    },
    {
        'User-Agent': 'Mozilla/5.0 (compatible; MSIE 9.0; Windows NT 6.1; WOW64; Trident/5.0; SLCC2; .NET CLR 2.0.50727; .NET CLR 3.5.30729)'
    },
    {
        'User-Agent': 'Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/4.0; SV1; QQDownload 732; .NET4.0C; .NET4.0E; SE 2.X MetaSr)'
    },
    {
        'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko'
    },
    {
        'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Maxthon/4.4.3.4000 Chrome/30.0.1599.101 Safari/537.36'
    }
]


for i in range(12, 100, 1):  # 获取电影信息 id
    time.sleep(2)

    r = requests.get(
        'https://movie.douban.com/j/chart/top_list'
        '?type=11&interval_id=50:40&action=&start=' + str(i * 20) + '&limit=20',
        proxies=getip(),
        headers=random.choice(headers)
    )  # 通过观察请求头可以得知，更改 type 与 id 后面的值可以获得不同类型的电影数据

    result = json.loads(r.text)

    # movies = result['data']
    # for movie in movies:
    #     j += 1
    #     info = getInfoByUrl(movie['url'])

    with open('ur.txt', 'a', encoding='utf-8') as f:
        f.write(str(result) + '\n')

