# import pymysql
#
# # 将数据储存到数据库
#
# with open('ur.txt', 'r', encoding='utf-8') as r:
#     data = r.readlines()
#
# for j in data:
#     k = str(j).split("rating")
#     for i in k:
#         try:
#             title = ""
#             score = ""
#             date = ""
#             poster = ""
#             actors = ""
#             regions = ""
#             type = ""
#             summary = ""
#
#             title = i.split('"title": "')[1].split('", "url":')[0]      # 标题
#             score = i.split('"score": "')[1].split('", "actors"')[0]    # 评分
#             date = i.split('"release_date": "')[1].split('", "actor_count"')[0]  # 时间
#             poster = i.split('"cover_url": "')[1].split('", "is_pla"')[0]  # 海报
#             actors = i.split('"actors": [')[1].split('], "is_watched"')[0] \
#                 .replace('"', '').replace('[', '').replace(']', '')      # 演员
#             regions = i.split('"regions": [')[1].split('], "title"')[0] \
#                 .replace('"', '').replace('[', '').replace(']', '')      # 地区
#             type = i.split('"types": [')[1].split('], "regions"')[0] \
#                 .replace('"', '').replace('[', '').replace(']', '')      # 类型
#             summary = i.split('"types": [')[1].split('], "regions"')[0] \
#                 .replace('"', '').replace('[', '').replace(']', '')      # 简介
#
#             if date == "":
#                 date = None
#
#             coon = pymysql.connect(
#                 host='localhost',
#                 user='root',
#                 passwd='Ljy7578363',
#                 db='django_movie'
#             )
#             cur = coon.cursor()
#
#             # sql = 'insert into myapp_movie (title, score, date, poster, actors, regions, type, summary) values (%s,%s,%s,%s,%s,%s,%s,%s)'
#             sql = 'insert into myapp_movie (`title`,`score`,`date`,`poster`,`actors`,`regions`,`type`,`summary`) values (%s,%s,%s,%s,%s,%s,%s,%s)'
#             cur.execute(sql, (title, score, date, poster, actors, regions, type, summary))
#
#             coon.commit()
#             cur.close()
#             coon.close()
#
#
#         except Exception as e:
#             print("写入失败：", e)
#             continue


import pymysql
import ast

# 1) 读入整个文件
with open('ur.txt', 'r', encoding='utf-8') as f:
    text = f.read().strip()

# 2) 从整段文本中切出每一个“顶层 list 片段”：[ ... ]
chunks = []
buf = []
depth = 0
in_chunk = False

for ch in text:
    if ch == '[':
        depth += 1
        in_chunk = True
        buf.append(ch)
        continue

    if in_chunk:
        buf.append(ch)

    if ch == ']':
        depth -= 1
        if in_chunk and depth == 0:
            chunk = ''.join(buf).strip()
            buf = []
            in_chunk = False
            # 忽略空列表 []
            if chunk != '[]':
                chunks.append(chunk)

# 3) 解析每个 list 片段并合并成一个总列表
all_data = []
for chunk in chunks:
    try:
        arr = ast.literal_eval(chunk)
        if isinstance(arr, list):
            all_data.extend(arr)
    except Exception as e:
        print("片段解析失败：", e)

print("解析到电影条数：", len(all_data))

# 4) 写入数据库
coon = pymysql.connect(
    host='localhost',
    user='root',
    passwd='Ljy7578363',
    db='django_movie',
    charset='utf8mb4'
)
cur = coon.cursor()

sql = '''
insert into myapp_movie
(`title`,`score`,`date`,`poster`,`actors`,`regions`,`type`,`summary`)
values (%s,%s,%s,%s,%s,%s,%s,%s)
'''

ok = 0
fail = 0

for item in all_data:
    try:
        title = item.get('title', '')
        score = item.get('score', '')
        date = item.get('release_date', None)
        poster = item.get('cover_url', '')
        actors = ','.join(item.get('actors', []))
        regions = ','.join(item.get('regions', []))
        type = ','.join(item.get('types', []))
        summary = ''   # 你这个数据里一般没有 summary 字段

        cur.execute(sql, (title, score, date, poster, actors, regions, type, summary))
        ok += 1

    except Exception as e:
        print("写入失败：", e)
        fail += 1

coon.commit()
cur.close()
coon.close()

print("写入成功：", ok, "写入失败：", fail)
