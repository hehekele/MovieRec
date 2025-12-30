# MovieRec - 基于混合推荐的个性化电影推荐系统的设计与实现

基于 **Django** 的个性化电影推荐系统

## 环境配置

- **后端**: Python 3.9, Django 4.2.26
- **数据库**: MySQL 
- **前端**: Bootstrap,  JavaScript

## 项目结构

```text
MovieRec/
├── manage.py
├── LightGCL/            # LightGCL算法
├── MovieRec/            # 项目配置
├── myapp/               # 核心业务逻辑
│   ├── models.py        # 数据库模型
│   ├── views.py         # 业务视图处理
│   └── recommender.py   # 混合推荐引擎逻辑
├── templates/           # HTML页面模板
├── spiders/             # 数据爬虫脚本
└── requirements.txt     # 项目依赖
```

## 快速开始

### 1. 环境准备
建议使用 Python 3.9 创建虚拟环境：
```bash
conda create --name myenv python=3.9
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 数据库配置
在 `MovieRec/settings.py` 中修改数据库连接信息：
```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "django_movie",
        "USER": "your_user",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "3306"
    }
}
```

### 4. 初始化数据库
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 启动系统
```bash
python manage.py runserver
```
## 推荐逻辑说明

目前本系统采用 **混合路由推荐策略**：
1. **活跃用户**：系统优先调用 `get_recommendations_by_actions`，根据用户最近点击电影的类型进行加权推荐。
2. **新注册用户**：系统调用 `get_recommendations_by_tags`，利用用户注册时勾选的初始标签进行推荐。
3. **未登录用户**：系统返回 `hot_movies`，展示全库高分精选，确保展示效果。

**预计算法优化方向：**

第一步：LightGCL 图特征提取 (特征引擎)

1. **构图**：将您的历史评分数据构建为用户-电影二部图。
2. **SVD 全局增强**：使用 `ApproxSVD`（论文核心）提取前 $q=5$ 阶的主成分。这一步能识别出即使没被直接观看，但在**全局语义上高度相关**的潜在电影。
3. **生成 Embedding**：得到稳健的 $User\_Embedding$ 和 $Movie\_Embedding$。

第二步：Reason4Rec 语义重排 (解释引擎)

1. **输入对齐**：将 LightGCL 召回的 Top-50 电影，结合 Reason4Rec 的 **Summarizer** 提取出的电影文本标签（如导演、题材）。
2. **CoT 推理生成**：调用训练好的 **Reasoner**，它会读取 LightGCL 发现的隐含关联，并结合文本给出解释。
   - *推理示例*：“虽然你没看过克里斯托弗·诺兰的电影，但由于你喜欢的其他电影在图结构上与诺兰作品高度相似（**LightGCL 挖掘**），且你偏好硬核科幻（**Reason4Rec 提炼**），因此推荐《信条》。”
3. **Logit 加权预测**：使用 **Predictor** 对理由进行打分，输出最终排序结果。


