import random
import os
from django.db.models import Q
from .models import Movie, UserAction

# 延迟导入 torch 以避免启动时崩溃
try:
    import torch
    from .recommender_engine.deepfm import DeepFM
    from .recommender_engine.utils import FeatureEncoder
    TORCH_AVAILABLE = True
except ImportError as e:
    print(f"警告: 未找到 PyTorch 或加载失败，DeepFM 将不可用。错误: {e}")
    TORCH_AVAILABLE = False
except Exception as e:
    print(f"警告: 加载推荐引擎时发生未知错误: {e}")
    TORCH_AVAILABLE = False

class MovieRecommender:
    """
    电影推荐引擎 (集成 DeepFM)
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MovieRecommender, cls).__new__(cls)
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        """初始化 DeepFM 模型和特征编码器"""
        self.has_model = False
        if not TORCH_AVAILABLE:
            return

        try:
            from django.conf import settings
            self.encoder = FeatureEncoder()
            feature_sizes = self.encoder.get_feature_sizes()
            self.model = DeepFM(feature_sizes)
            
            # 加载训练好的权重
            model_path = os.path.join(settings.BASE_DIR, 'models_bin', 'deepfm.pth')
            if os.path.exists(model_path):
                # map_location 处理在没有 GPU 的机器上加载 GPU 训练的模型
                self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
                print(f"成功加载 DeepFM 模型权重: {model_path}")
            else:
                print(f"未找到模型权重文件 {model_path}，将使用随机初始化参数进行演示。")
            
            self.model.eval()
            self.has_model = True
        except Exception as e:
            print(f"DeepFM 初始化失败: {e}")
            self.has_model = False

    def get_hybrid_recommendations(self, user, top_k=8):
        """
        混合推荐逻辑：
        1. 算法推荐：使用 DeepFM 进行排序 (如果模型可用)
        2. 实时兴趣：基于用户最近点击过的电影类型进行推荐
        3. 初始兴趣：基于注册时勾选的偏好标签进行推荐
        4. 热门推荐：如果以上都没有，推荐高分电影
        """
        final_recommendations = []
        strategy_used = "None"

        if user and user.is_authenticated:
            # 优先尝试 DeepFM 推荐
            if self.has_model:
                final_recommendations = self.get_deepfm_recommendations(user, top_k)
                if final_recommendations:
                    strategy_used = "DeepFM 智能推荐"
            
            # 如果 DeepFM 没结果，回退到规则推荐
            if not final_recommendations:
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

    def get_deepfm_recommendations(self, user, top_k=8):
        """使用 DeepFM 模型进行推理推荐"""
        try:
            # 1. 编码用户信息
            user_features = self.encoder.encode_user(user)
            
            # 2. 获取待打分的电影 (这里简单取 100 部候选)
            # 实际系统中会有召回阶段
            candidates = Movie.objects.all().order_by('?')[:100]
            
            # 3. 准备模型输入
            input_list = []
            candidate_list = []
            for m in candidates:
                movie_features = self.encoder.encode_movie(m)
                # DeepFM 输入: [uid, sex, age, occ, mid]
                full_features = user_features + movie_features
                input_list.append(full_features)
                candidate_list.append(m)
            
            x = torch.LongTensor(input_list)
            
            # 4. 推理
            with torch.no_grad():
                scores = self.model(x).squeeze().tolist()
            
            # 5. 排序并取 Top-K
            scored_candidates = list(zip(candidate_list, scores))
            scored_candidates.sort(key=lambda x: x[1], reverse=True)
            
            return [x[0] for x in scored_candidates[:top_k]]
        except Exception as e:
            print(f"DeepFM 推理失败: {e}")
            return []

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

        # 构造查询条件，防止空值
        q_objects = Q()
        if target_movie.type:
            # 取第一个类型进行匹配，提高相关度
            main_type = target_movie.type.split('|')[0] if '|' in target_movie.type else target_movie.type
            q_objects |= Q(type__icontains=main_type)
        
        if target_movie.actors:
            # 取第一个演员进行匹配
            main_actor = target_movie.actors.split(',')[0] if ',' in target_movie.actors else target_movie.actors
            q_objects |= Q(actors__icontains=main_actor)

        if not q_objects:
            # 如果没有类型和演员，返回高分电影
            return Movie.objects.exclude(id=movie_id).order_by('-score')[:top_k]

        similar_movies = Movie.objects.filter(q_objects).exclude(id=movie_id).order_by('-score')[:top_k]
        
        return similar_movies

# 全局唯一实例
recommender = MovieRecommender()
