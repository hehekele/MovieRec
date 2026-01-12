import os
import django
import sys
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split

# 1. 设置 Django 环境
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MovieRec.settings')
django.setup()

from myapp.models import UserAction, UserInfo, Movie
from myapp.recommender_engine.deepfm import DeepFM
from myapp.recommender_engine.utils import FeatureEncoder, MovieLensDataset

def train():
    # 2. 准备数据
    print("正在从数据库加载评分数据...")
    encoder = FeatureEncoder()
    
    # 使用 values_list 显著提高加载速度
    actions = UserAction.objects.filter(action_type='score').values_list(
        'user__user_ID', 'user__sex', 'user__age', 'user__occupation', 
        'movie__id', 'score'
    )
    
    user_feats = []
    movie_feats = []
    labels = []
    
    count = actions.count()
    print(f"提取特征中 (总计 {count} 条记录)...")
    
    for user_ID, sex, age, occupation, movie_id, score in actions:
        # 直接根据映射转换，避免对象属性访问
        uid = encoder.user_id_map.get(user_ID, 0)
        sex_idx = encoder.sex_map.get(sex, 0)
        age_idx = encoder.age_map.get(age, 2)
        occ_idx = occupation if 0 <= occupation <= 20 else 0
        mid = encoder.movie_id_map.get(movie_id, 0)
        
        user_feats.append([uid, sex_idx, age_idx, occ_idx])
        movie_feats.append([mid])
        labels.append(score)
    
    print("数据加载完成，转换为 Tensor...")
    dataset = MovieLensDataset(user_feats, movie_feats, labels)
    
    # 划分训练集和测试集 (80% 训练, 20% 测试)
    train_size = int(0.8 * len(dataset))
    test_size = len(dataset) - train_size
    train_dataset, test_dataset = random_split(dataset, [train_size, test_size])
    
    train_loader = DataLoader(train_dataset, batch_size=1024, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=1024, shuffle=False)
    
    # 3. 初始化模型
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"使用设备: {device}")
    
    feature_sizes = encoder.get_feature_sizes()
    model = DeepFM(feature_sizes).to(device)
    
    criterion = nn.MSELoss() # 评分预测使用均方误差
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-5)
    
    # 4. 训练循环
    epochs = 10
    print("开始训练 DeepFM 模型...")
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device).view(-1, 1)
            
            optimizer.zero_grad()
            outputs = model(x)
            loss = criterion(outputs, y)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        # 验证
        model.eval()
        test_loss = 0
        with torch.no_grad():
            for x, y in test_loader:
                x, y = x.to(device), y.to(device).view(-1, 1)
                outputs = model(x)
                loss = criterion(outputs, y)
                test_loss += loss.item()
        
        print(f"Epoch [{epoch+1}/{epochs}], Train Loss: {total_loss/len(train_loader):.4f}, Test Loss: {test_loss/len(test_loader):.4f}")

    # 5. 保存模型
    save_path = os.path.join(current_dir, 'models_bin', 'deepfm.pth')
    torch.save(model.state_dict(), save_path)
    print(f"✅ 模型训练完成并保存至: {save_path}")

if __name__ == '__main__':
    # 检查是否有数据
    if UserAction.objects.count() == 0:
        print("❌ 错误: 数据库中没有评分数据，请先运行 import_ml1m.py")
    else:
        train()
