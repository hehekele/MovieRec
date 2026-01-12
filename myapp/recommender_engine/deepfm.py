import torch
import torch.nn as nn
import torch.nn.functional as F

class DeepFM(nn.Module):
    def __init__(self, feature_sizes, embedding_size=8, hidden_dims=[64, 32], dropout=[0.2, 0.2]):
        """
        DeepFM 模型
        :param feature_sizes: 每个特征的类别数量列表 (sparse features)
        :param embedding_size: 嵌入维度
        :param hidden_dims: 深度部分的隐藏层维度
        :param dropout: Dropout 概率
        """
        super(DeepFM, self).__init__()
        self.field_size = len(feature_sizes)
        self.feature_sizes = feature_sizes
        self.embedding_size = embedding_size

        # FM 部分 - 一阶特征 (Linear)
        self.fm_1st = nn.ModuleList([nn.Embedding(size, 1) for size in feature_sizes])
        self.fm_1st_bias = nn.Parameter(torch.zeros(1))

        # FM 部分 - 二阶特征 (Embedding)
        self.embeddings = nn.ModuleList([nn.Embedding(size, embedding_size) for size in feature_sizes])

        # Deep 部分
        input_dim = self.field_size * embedding_size
        layers = []
        for dim in hidden_dims:
            layers.append(nn.Linear(input_dim, dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout[0]))
            input_dim = dim
        self.deep = nn.Sequential(*layers)
        self.deep_out = nn.Linear(input_dim, 1)

    def forward(self, x):
        """
        :param x: LongTensor of shape (batch_size, field_size)
        """
        # --- FM 一阶 ---
        fm_1st_out = sum([self.fm_1st[i](x[:, i]) for i in range(self.field_size)]) # (batch, 1)
        fm_1st_out = fm_1st_out + self.fm_1st_bias

        # --- FM 二阶 ---
        # 得到所有 field 的 embedding: (batch, field_size, embedding_size)
        emb = torch.stack([self.embeddings[i](x[:, i]) for i in range(self.field_size)], dim=1)
        
        # 二阶交互公式优化版: 0.5 * ( (sum(e))^2 - sum(e^2) )
        sum_emb = torch.sum(emb, dim=1) # (batch, embedding_size)
        sum_emb_square = sum_emb ** 2
        
        square_sum_emb = torch.sum(emb ** 2, dim=1) # (batch, embedding_size)
        
        fm_2nd_out = 0.5 * torch.sum(sum_emb_square - square_sum_emb, dim=1, keepdim=True) # (batch, 1)

        # --- Deep 部分 ---
        deep_in = emb.view(-1, self.field_size * self.embedding_size) # flatten
        deep_out = self.deep_out(self.deep(deep_in)) # (batch, 1)

        # 合并输出
        out = fm_1st_out + fm_2nd_out + deep_out
        # 如果是评分预测，通常不用 sigmoid；如果是点击率预测，用 torch.sigmoid(out)
        return out
