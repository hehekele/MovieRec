import os
import django
import sys
import random
from django.contrib.auth.hashers import make_password

# 设置 Django 环境
current_dir = os.path.dirname(os.path.abspath(__file__))
project_path = current_dir
sys.path.append(project_path)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MovieRec.settings')
django.setup()

from myapp.models import Movie, UserInfo, UserAction

# 全量数据导入配置
BATCH_SIZE = 10000  # 电影和用户批量
RATING_BATCH_SIZE = 50000 # 评分数据量大，分批插入

def import_movies():
    print("正在清空旧数据 (电影、评分、用户)...")
    UserAction.objects.all().delete()
    Movie.objects.all().delete()
    UserInfo.objects.filter(username__startswith='user_').delete()
    
    print("正在导入全量 ML-1M 电影数据...")
    movies_file = os.path.join(project_path, 'data', 'ml-1m', 'movies.dat')
    movies_to_create = []
    
    with open(movies_file, 'r', encoding='latin-1') as f:
        for line in f:
            parts = line.strip().split('::')
            if len(parts) == 3:
                mid, title, genres = parts
                mid_int = int(mid)
                movies_to_create.append(Movie(
                    id=mid_int,
                    title=title,
                    type=genres.replace('|', '/'),
                    score=round(random.uniform(3.0, 5.0), 1), 
                    poster=f"https://picsum.photos/seed/{mid}/200/300"
                ))
    
    Movie.objects.bulk_create(movies_to_create)
    print(f"✅ 成功导入 {len(movies_to_create)} 部电影。")

def import_users():
    print("正在导入全量 ML-1M 用户数据...")
    users_file = os.path.join(project_path, 'data', 'ml-1m', 'users.dat')
    users_to_create = []
    
    # 预先生成一个加密后的密码，极速导入且保证能正常登录
    print("正在预生成通用密码哈希...")
    hashed_password = make_password("password123")
    
    with open(users_file, 'r', encoding='latin-1') as f:
        for line in f:
            parts = line.strip().split('::')
            if len(parts) == 5:
                uid, gender, age, occ, zip_code = parts
                username = f"user_{uid}"
                users_to_create.append(UserInfo(
                    username=username,
                    password=hashed_password,
                    email=f"{username}@example.com",
                    user_ID=uid,
                    nickname=f"ML用户_{uid}",
                    sex=gender,
                    age=int(age),
                    occupation=int(occ),
                    is_active=True
                ))
    
    UserInfo.objects.bulk_create(users_to_create)
    print(f"✅ 成功导入 {len(users_to_create)} 个用户。")

def import_ratings():
    print("正在准备导入 100 万条评分数据...")
    ratings_file = os.path.join(project_path, 'data', 'ml-1m', 'ratings.dat')
    
    print("正在缓存基础数据以提速...")
    user_map = {u.username: u for u in UserInfo.objects.filter(username__startswith='user_')}
    movie_ids = set(Movie.objects.values_list('id', flat=True))
    
    actions_to_create = []
    total_count = 0
    
    with open(ratings_file, 'r', encoding='latin-1') as f:
        for line in f:
            parts = line.strip().split('::')
            if len(parts) == 4:
                uid, mid, rating, ts = parts
                username = f"user_{uid}"
                mid_int = int(mid)
                
                if username in user_map and mid_int in movie_ids:
                    actions_to_create.append(UserAction(
                        user=user_map[username],
                        movie_id=mid_int,
                        action_type='score',
                        score=float(rating)
                    ))
                    
                    if len(actions_to_create) >= RATING_BATCH_SIZE:
                        UserAction.objects.bulk_create(actions_to_create)
                        total_count += len(actions_to_create)
                        print(f"已导入 {total_count} 条评分...")
                        actions_to_create = []
    
    # 插入剩余数据
    if actions_to_create:
        UserAction.objects.bulk_create(actions_to_create)
        total_count += len(actions_to_create)
    
    print(f"✅ 成功导入 {total_count} 条评分数据。")

if __name__ == '__main__':
    import_movies()
    import_users()
    import_ratings()
    print("\n🚀 全量数据导入任务圆满完成！")
    print(f"最终统计：{Movie.objects.count()} 部电影, {UserInfo.objects.count()} 个用户, {UserAction.objects.count()} 条评分")
