import numpy as np
import torch
from torch.utils.data import Dataset
from myapp.models import UserInfo, Movie

class FeatureEncoder:
    """
    负责将 Django 模型数据转换为 DeepFM 的输入张量
    """
    def __init__(self):
        # 这里的硬编码需要与 models.py 中的 choices 对应
        self.sex_map = {'M': 0, 'F': 1}
        self.age_map = {1: 0, 18: 1, 25: 2, 35: 3, 45: 4, 50: 5, 56: 6}
        # 职业已经是 0-20 的整数，直接用即可
        
        # 映射全局 ID 到 0-N 的连续索引
        # 注意：ML-1M 的 ID 并不是连续的，模型 Embedding 需要连续索引
        self.all_movie_ids = sorted(list(Movie.objects.values_list('id', flat=True)))
        self.movie_id_map = {mid: i for i, mid in enumerate(self.all_movie_ids)}
        
        # 映射 user_ID (ML-1M 的原始 ID)
        self.all_user_ids = sorted(list(UserInfo.objects.filter(username__startswith='user_').values_list('user_ID', flat=True)))
        self.user_id_map = {uid: i for i, uid in enumerate(self.all_user_ids)}

    def encode_user(self, user):
        """将 UserInfo 对象转换为特征向量"""
        # [user_idx, sex_idx, age_idx, occ_idx]
        uid = self.user_id_map.get(user.user_ID, 0)
        sex = self.sex_map.get(user.sex, 0)
        age = self.age_map.get(user.age, 2) # 默认 25 岁
        occ = user.occupation if 0 <= user.occupation <= 20 else 0
        return [uid, sex, age, occ]

    def encode_movie(self, movie):
        """将 Movie 对象转换为特征向量"""
        # [movie_idx]
        mid = self.movie_id_map.get(movie.id, 0)
        return [mid]

    def get_feature_sizes(self):
        """返回 DeepFM 需要的 feature_sizes"""
        return [
            len(self.all_user_ids) + 1, # UserID
            2,                          # Sex
            7,                          # Age
            21,                         # Occupation
            len(self.all_movie_ids) + 1 # MovieID
        ]

class MovieLensDataset(Dataset):
    def __init__(self, user_features, movie_features, labels):
        self.user_features = torch.LongTensor(user_features)
        self.movie_features = torch.LongTensor(movie_features)
        self.labels = torch.FloatTensor(labels)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        # 拼接特征: [user_features, movie_features]
        # 例如: [uid, sex, age, occ, mid]
        x = torch.cat([self.user_features[idx], self.movie_features[idx]])
        y = self.labels[idx]
        return x, y
