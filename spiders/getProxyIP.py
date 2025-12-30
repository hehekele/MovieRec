# import requests
# import threading
# import parsel
# import random
# import time
# from typing import Optional
#
# # UA池
# USER_AGENTS = [
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36 OPR/26.0.1656.60',
#     'Opera/8.0 (Windows NT 5.1; U; en)',
#     'Mozilla/5.0 (Windows NT 5.1; U; en; rv:1.8.1) Gecko/20061208 Firefox/2.0.0 Opera 9.50',
#     'Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; en) Opera 9.50',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:34.0) Gecko/20100101 Firefox/34.0',
#     'Mozilla/5.0 (X11; U; Linux x86_64; zh-CN; rv:1.9.2.10) Gecko/20100922 Ubuntu/10.10 (maverick) Firefox/3.6.10',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/534.57.2 (KHTML, like Gecko) Version/5.1.7 Safari/534.57.2',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.71 Safari/537.36',
#     'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.11 (KHTML, like Gecko) Chrome/23.0.1271.64 Safari/537.11',
#     'Mozilla/5.0 (Windows; U; Windows NT 6.1; en-US) AppleWebKit/534.16 (KHTML, like Gecko) Chrome/10.0.648.133 Safari/534.16',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/30.0.1599.101 Safari/537.36',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/536.11 (KHTML, like Gecko) Chrome/20.0.1132.11 TaoBrowser/2.0 Safari/536.11',
#     'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.1 (KHTML, like Gecko) Chrome/21.0.1180.71 Safari/537.1 LBBROWSER',
#     'Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; SV1; QQDownload 732; .NET4.0C; .NET4.0E)',
#     'Mozilla/5.0 (Windows NT 5.1) AppleWebKit/535.11 (KHTML, like Gecko) Chrome/17.0.963.84 Safari/535.11 SE 2.X MetaSr 1.0',
#     'Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/4.0; SV1; QQDownload 732; .NET4.0C; .NET4.0E; SE 2.X MetaSr 1.0)',
# ]
#
# PROXY_FILE = "proxy.txt"
# VALID_FILE = "valid.txt"
#
# lock = threading.Lock()
# session = requests.Session()
#
#
# def rand_headers():
#     return {"User-Agent": random.choice(USER_AGENTS)}
#
#
# def getProxy():
#     starttime = time.time()
#     getCloudProxy()
#     # get89Proxy()
#     # getQuickProxy()
#     endtime = time.time()
#     print(f"爬取代理花费 {endtime - starttime:.2f}s")
#
#
# def getCloudProxy():
#     print("爬取云代理IP中--------")
#     num = 0
#     with open(PROXY_FILE, "a", encoding="utf-8") as proxyFile:
#         for page in range(1, 8):
#             for stype in range(1, 3):
#                 time.sleep(random.randint(1, 3))
#                 print(f"正在抓取 stype={stype} 的第 {page} 页数据")
#                 url = f"http://www.ip3366.net/free/?stype={stype}&page={page}"
#                 try:
#                     r = session.get(url=url, headers=rand_headers(), timeout=10)
#                     r.encoding = r.apparent_encoding
#                     selector = parsel.Selector(r.text)
#                     trs = selector.xpath("//table/tbody/tr")
#                     for tr in trs:
#                         ip = tr.xpath("./td[1]/text()").get()
#                         port = tr.xpath("./td[2]/text()").get()
#                         protocol = tr.xpath("./td[4]/text()").get()
#                         if ip and port and protocol:
#                             proxyFile.write(f"{ip}|{port}|{protocol}\n")
#                             num += 1
#                 except Exception:
#                     continue
#     print(f"爬取云代理IP {num} 条")
#
#
# def getQuickProxy():
#     print("爬取快代理中------")
#     num = 0
#     with open(PROXY_FILE, "a", encoding="utf-8") as proxyFile:
#         for page in range(1, 3):
#             for t in ["inha", "intr"]:
#                 time.sleep(random.randint(1, 3))
#                 print(f"正在抓取类型 {t} 第 {page} 页数据")
#                 url = f"https://www.kuaidaili.com/free/{t}/{page}/"
#                 try:
#                     r = session.get(url=url, headers=rand_headers(), timeout=10)
#                     r.encoding = r.apparent_encoding
#                     selector = parsel.Selector(r.text)
#                     trs = selector.xpath("//table/tbody/tr")
#                     for tr in trs:
#                         ip = tr.xpath("./td[1]/text()").get()
#                         port = tr.xpath("./td[2]/text()").get()
#                         protocol = tr.xpath("./td[4]/text()").get()
#                         if ip and port and protocol:
#                             proxyFile.write(f"{ip.strip()}|{port.strip()}|{protocol.strip()}\n")
#                             num += 1
#                 except Exception:
#                     continue
#     print(f"爬取快代理IP {num} 条")
#
#
# def get89Proxy():
#     print("爬取89代理IP中--------")
#     num = 0
#     with open(PROXY_FILE, "a", encoding="utf-8") as proxyFile:
#         for page in range(1, 156):
#             time.sleep(random.randint(1, 3))
#             print(f"正在抓取第 {page} 页数据")
#             url = f"https://www.89ip.cn/index_{page}.html"
#             try:
#                 r = session.get(url=url, headers=rand_headers(), timeout=10)
#                 r.encoding = r.apparent_encoding
#                 selector = parsel.Selector(r.text)
#                 trs = selector.xpath("//table/tbody/tr")
#                 for tr in trs:
#                     ip = tr.xpath("./td[1]/text()").get()
#                     port = tr.xpath("./td[2]/text()").get()
#                     if ip and port:
#                         ip = ip.strip()
#                         port = port.strip()
#                         proxyFile.write(f"{ip}|{port}|HTTP\n")  # 89ip 默认按 HTTP 记
#                         num += 1
#             except Exception:
#                 continue
#     print(f"爬取89代理IP {num} 条")
#
#
# def verifyProxy(ip: str) -> bool:
#     """
#     验证代理有效性：同时测 http 和 https
#     """
#     headers = rand_headers()
#     test_http = "http://www.baidu.com"
#     test_https = "https://news.qq.com/"  # https 测试（可换成你自己站点）
#
#     proxies = {"http": f"http://{ip}", "https": f"http://{ip}"}
#
#     try:
#         r1 = session.get(test_http, headers=headers, proxies=proxies, timeout=3)
#         if r1.status_code != 200:
#             return False
#         r2 = session.get(test_https, headers=headers, proxies=proxies, timeout=5, verify=False)
#         return r2.status_code == 200
#     except Exception:
#         return False
#
#
# def verifyProxyList():
#     """
#     多线程验证：从 proxy.txt 逐行取出，验证后写入 valid.txt
#     """
#     while True:
#         with lock:
#             with open(PROXY_FILE, "r", encoding="utf-8") as f:
#                 lines = f.readlines()
#
#             # 找到第一条还没处理的（用内存队列更好，这里尽量少改你的流程）
#             # 为了让线程共享“读指针”，我们改成：用全局下标队列
#         break
#
#
# # ---- 更推荐：一次性读入代理列表，然后多线程分片验证 ----
# def load_proxy_lines():
#     with open(PROXY_FILE, "r", encoding="utf-8") as f:
#         return [line.strip() for line in f if line.strip()]
#
#
# def worker_verify(chunk, out_list):
#     for ipinfo in chunk:
#         parts = ipinfo.split("|")
#         if len(parts) < 2:
#             continue
#         ip = parts[0].strip()
#         port = parts[1].strip()
#         realip = f"{ip}:{port}"
#         if verifyProxy(realip):
#             with lock:
#                 print(f"---Success: {realip}")
#             out_list.append(ipinfo)
#
#
# def split_chunks(lst, n):
#     # 分成 n 份
#     k, m = divmod(len(lst), n)
#     return [lst[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(n)]
#
#
# def useProxy():
#     ips = []
#     with open(VALID_FILE, "r", encoding="utf-8") as f:
#         for line in f:
#             line = line.strip()
#             if not line:
#                 continue
#             parts = line.split("|")
#             if len(parts) < 2:
#                 continue
#             ip = parts[0].strip()
#             port = parts[1].strip()
#             ips.append(f"{ip}:{port}")
#
#     print(f"可用代理数量: {len(ips)}")
#     if not ips:
#         return
#
#     targetUrl = "https://news.qq.com/"
#     for i in range(10):
#         proxyip = random.choice(ips)
#         proxies = {"http": f"http://{proxyip}", "https": f"http://{proxyip}"}
#         try:
#             r = session.get(targetUrl, proxies=proxies, verify=False, timeout=15, headers=rand_headers())
#             r.encoding = r.apparent_encoding
#             print(f"[{i}] proxy={proxyip} status={r.status_code} len={len(r.text)}")
#         except Exception:
#             continue
#
#
# if __name__ == "__main__":
#     # 清空文件
#     open(PROXY_FILE, "w", encoding="utf-8").close()
#     open(VALID_FILE, "w", encoding="utf-8").close()
#
#     # 1) 爬代理
#     getProxy()
#
#     # 2) 多线程验证
#     starttime = time.time()
#     proxy_lines = load_proxy_lines()
#
#     thread_num = 30
#     chunks = split_chunks(proxy_lines, thread_num)
#     valid_buffer = []  # 线程写入的结果缓冲
#     threads = []
#     for chunk in chunks:
#         t = threading.Thread(target=worker_verify, args=(chunk, valid_buffer))
#         threads.append(t)
#         t.start()
#
#     for t in threads:
#         t.join()
#
#     # 写入 valid.txt（集中写一次，避免频繁IO）
#     with open(VALID_FILE, "a", encoding="utf-8") as f:
#         for item in valid_buffer:
#             f.write(item + "\n")
#
#     endtime = time.time()
#     print(f"验证代理IP花费时间 {endtime - starttime:.2f}s")
#
#     # 3) 使用代理测试
#     useProxy()

import requests
import threading
import parsel
import random
import time
from queue import Queue

# =========================
# UA池
# =========================
user_agents = [
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36 OPR/26.0.1656.60',
    'Opera/8.0 (Windows NT 5.1; U; en)',
    'Mozilla/5.0 (Windows NT 5.1; U; en; rv:1.8.1) Gecko/20061208 Firefox/2.0.0 Opera 9.50',
    'Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; en) Opera 9.50',
    'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:34.0) Gecko/20100101 Firefox/34.0',
    'Mozilla/5.0 (X11; U; Linux x86_64; zh-CN; rv:1.9.2.10) Gecko/20100922 Ubuntu/10.10 (maverick) Firefox/3.6.10',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/534.57.2 (KHTML, like Gecko) Version/5.1.7 Safari/534.57.2',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.71 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.11 (KHTML, like Gecko) Chrome/23.0.1271.64 Safari/537.11',
    'Mozilla/5.0 (Windows; U; Windows NT 6.1; en-US) AppleWebKit/534.16 (KHTML, like Gecko) Chrome/10.0.648.133 Safari/534.16',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/30.0.1599.101 Safari/537.36',
    'Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/536.11 (KHTML, like Gecko) Chrome/20.0.1132.11 TaoBrowser/2.0 Safari/536.11',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.1 (KHTML, like Gecko) Chrome/21.0.1180.71 Safari/537.1 LBBROWSER',
    'Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; SV1; QQDownload 732; .NET4.0C; .NET4.0E)',
    'Mozilla/5.0 (Windows NT 5.1) AppleWebKit/535.11 (KHTML, like Gecko) Chrome/17.0.963.84 Safari/535.11 SE 2.X MetaSr 1.0',
    'Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/4.0; SV1; QQDownload 732; .NET4.0C; .NET4.0E; SE 2.X MetaSr 1.0)',
]

PROXY_TXT = "proxy.txt"
VALID_TXT = "valid.txt"

# =========================
# 抓取代理
# =========================
def getProxy():
    starttime = time.time()

    # 只开 89 代理（你日志里就是用的它）
    get89Proxy()

    endtime = time.time()
    print(f"爬取代理花费{endtime-starttime:.3f}s")


def get89Proxy():
    print("爬取89代理IP中--------")
    num = 0
    with open(PROXY_TXT, "a", encoding="utf-8") as proxyFile:
        for page in range(1, 15):  # 你日志抓到第14页，这里保持一致
            time.sleep(random.randint(1, 2))
            print(f"正在抓取第{page}页数据")
            url = f'https://www.89ip.cn/index_{page}.html'
            headers = {'User-Agent': random.choice(user_agents)}

            try:
                response = requests.get(url=url, headers=headers, timeout=10)
                response.encoding = response.apparent_encoding
            except Exception as e:
                print("请求失败:", e)
                continue

            selector = parsel.Selector(response.text)
            trs = selector.xpath('//table/tbody/tr')
            for tr in trs:
                ip = tr.xpath('./td[1]/text()').get()
                port = tr.xpath('./td[2]/text()').get()
                if not ip or not port:
                    continue
                ip = ip.strip()
                port = port.strip()
                protocol = 'http'  # 89ip 页面大多是 http，先按 http 存
                proxyFile.write(f"{ip}|{port}|{protocol}\n")
                num += 1

    print(f"爬取89代理IP{num}条")


# =========================
# 验证代理（多线程 + Queue）
# =========================
def _check_one(ip: str, port: str, protocol: str, timeout=3) -> bool:
    """
    返回 True 表示可用（至少能 http + https 访问）
    """
    headers = {'User-Agent': random.choice(user_agents)}
    proto = (protocol or "http").lower()
    if proto not in ("http", "https"):
        proto = "http"

    ip_port = f"{ip}:{port}"
    proxies = {
        "http":  f"{proto}://{ip_port}",
        "https": f"{proto}://{ip_port}",
    }

    try:
        # 1) http 测试
        r1 = requests.get("http://www.baidu.com", proxies=proxies, timeout=timeout, headers=headers)
        if r1.status_code != 200:
            return False

        # 2) https 测试（很关键：你后面要爬 https 的 qq news）
        r2 = requests.get("https://www.baidu.com", proxies=proxies, timeout=timeout, headers=headers)
        return r2.status_code == 200
    except Exception:
        return False


def verify_all(thread_num=30):
    """
    从 proxy.txt 读取 -> 验证 -> 写入 valid.txt
    """
    q = Queue(maxsize=5000)
    out_lock = threading.Lock()

    # 先读入队列（单线程读文件最稳）
    with open(PROXY_TXT, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                q.put(line)

    total = q.qsize()
    print(f"待验证代理数: {total}")

    def worker():
        while True:
            try:
                item = q.get_nowait()
            except Exception:
                break

            parts = item.split("|")
            if len(parts) < 2:
                q.task_done()
                continue

            ip = parts[0].strip()
            port = parts[1].strip()
            protocol = parts[2].strip() if len(parts) >= 3 else "http"

            ok = _check_one(ip, port, protocol)

            if ok:
                with out_lock:
                    with open(VALID_TXT, "a", encoding="utf-8") as valid:
                        valid.write(f"{ip}|{port}|{protocol}\n")
                    print("Success:", f"{ip}:{port}", protocol)

            q.task_done()

    start = time.time()
    threads = []
    for _ in range(thread_num):
        t = threading.Thread(target=worker)
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    end = time.time()
    print(f"验证代理IP花费时间{end-start:.3f}s")


# =========================
# 使用代理测试访问目标站
# =========================
def load_valid_ips(path=VALID_TXT):
    ips = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 2:
                    continue
                ip = parts[0].strip()
                port = parts[1].strip()
                protocol = parts[2].strip().lower() if len(parts) >= 3 else "http"
                if protocol not in ("http", "https"):
                    protocol = "http"
                ips.append((f"{ip}:{port}", protocol))
    except FileNotFoundError:
        return []
    return ips


def useProxy():
    ips = load_valid_ips()
    print("可用代理列表:", ips)

    if not ips:
        print("没有可用代理：valid.txt 为空（或验证全部失败）")
        return

    targetUrl = "https://news.qq.com/"
    for i in range(10):
        ip_port, proto = random.choice(ips)
        proxies = {
            "http":  f"{proto}://{ip_port}",
            "https": f"{proto}://{ip_port}",
        }
        try:
            r = requests.get(targetUrl, proxies=proxies, timeout=10, headers={"User-Agent": random.choice(user_agents)})
            print(f"[{i}] OK {ip_port} {proto} status={r.status_code} len={len(r.text)}")
        except Exception as e:
            print(f"[{i}] FAIL {ip_port} {proto} err={e}")


# =========================
# main
# =========================
if __name__ == '__main__':
    # 清空文件
    with open(PROXY_TXT, "w", encoding="utf-8") as f:
        f.write("")
    with open(VALID_TXT, "w", encoding="utf-8") as f:
        f.write("")

    # 1) 抓代理
    getProxy()

    # 2) 验证代理
    verify_all(thread_num=30)

    # 3) 随机用代理访问目标站
    useProxy()

