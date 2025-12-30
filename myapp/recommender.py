import random
from django.db.models import Q
from .models import Movie, UserAction

class MovieRecommender:
    """
    电影推荐引擎
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MovieRecommender, cls).__new__(cls)
        return cls._instance

    def get_hybrid_recommendations(self, user, top_k=8):
        """
        混合推荐逻辑：
        1. 实时兴趣：基于用户最近点击过的电影类型进行推荐
        2. 初始兴趣：基于注册时勾选的偏好标签进行推荐
        3. 热门推荐：如果以上都没有，推荐高分电影
        """
        final_recommendations = []
        strategy_used = "None"

        if user and user.is_authenticated:
            # 获取用户最近的行为 (最近 10 次点击)
            user_actions = UserAction.objects.filter(user=user).order_by('-created_at')[:10]
            
            # 基于近期行为的推荐
            if user_actions.exists():
                final_recommendations = self.get_recommendations_by_actions(user_actions, top_k)
                if final_recommendations:
                    strategy_used = "基于近期点击"
            
            # 基于注册偏好的推荐
            if not final_recommendations and user.fav_types:
                final_recommendations = self.get_recommendations_by_tags(user.fav_types, top_k)
                if final_recommendations:
                    strategy_used = "基于注册偏好"

        # 高分电影
        if not final_recommendations:
            hot_movies = list(Movie.objects.all().order_by('-score')[:50])
            if len(hot_movies) >= top_k:
                final_recommendations = random.sample(hot_movies, top_k)
            else:
                final_recommendations = hot_movies
            strategy_used = "热门精选"

        print(f"推荐系统决策: 用户={user.username if user.is_authenticated else '游客'}, 策略={strategy_used}")
        return final_recommendations, strategy_used

    def get_recommendations_by_tags(self, fav_types, top_k=8):
        """根据标签字符串匹配电影"""
        fav_list = [t.strip() for t in fav_types.split(',') if t.strip()]
        if not fav_list:
            return []
            
        q_objects = Q()
        # 匹配前 3 个标签
        for t in fav_list[:3]:
            q_objects |= Q(type__icontains=t)
            
        return list(Movie.objects.filter(q_objects).order_by('-score')[:top_k])

    def get_recommendations_by_actions(self, user_actions, top_k=8):
        """根据用户最近点击过的电影类型进行推荐"""
        user_fav_types = set()
        for action in user_actions:
            movie = action.movie
            if movie.type:
                types = [t.strip() for t in movie.type.replace('/', ',').split(',') if t.strip()]
                user_fav_types.update(types)
        
        if not user_fav_types:
            return []
            
        q_objects = Q()
        # 取前 3 个类型进行模糊匹配
        for t in list(user_fav_types)[:3]:
            q_objects |= Q(type__icontains=t)
            
        # 排除用户已经看过的电影
        viewed_ids = [action.movie.id for action in user_actions]
        return list(Movie.objects.filter(q_objects).exclude(id__in=viewed_ids).order_by('-score')[:top_k])

    def get_content_recommendations(self, movie_id, top_k=8):
        """详情页：相似电影推荐基于同类型或同演员"""
        try:
            target_movie = Movie.objects.get(id=movie_id)
        except Movie.DoesNotExist:
            return []

        similar_movies = Movie.objects.filter(
            Q(type__icontains=target_movie.type) | Q(actors__icontains=target_movie.actors)
        ).exclude(id=movie_id).order_by('-score')[:top_k]
        
        return similar_movies

# 全局唯一实例
recommender = MovieRecommender()
