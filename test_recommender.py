import os
import django
import sys

# 设置 Django 环境
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MovieRec.settings')
django.setup()

from myapp.recommender import MovieRecommender
from myapp.models import UserInfo

def test_recommendation():
    recommender = MovieRecommender()
    
    # 找一个测试用户 (ML-1M 导入的用户)
    test_user = UserInfo.objects.filter(username__startswith='user_').first()
    
    if not test_user:
        print("未找到测试用户，请确保已运行 import_ml1m.py")
        return

    print(f"测试用户: {test_user.username} (性别: {test_user.sex}, 年龄: {test_user.age})")
    
    # 获取推荐
    recommendations, strategy = recommender.get_hybrid_recommendations(test_user, top_k=5)
    
    print(f"推荐策略: {strategy}")
    print("\n--- 推荐结果 ---")
    for i, movie in enumerate(recommendations):
        print(f"{i+1}. {movie.title} (评分: {movie.score}, 类型: {movie.type})")

if __name__ == '__main__':
    test_recommendation()
