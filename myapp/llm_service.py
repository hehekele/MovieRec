import requests
import json
from django.conf import settings

class LLMService:
    """
    大模型服务类，用于生成可解释推荐理由及多模态交互
    """
    def __init__(self):
        self.api_key = getattr(settings, 'LLM_API_KEY', 'sk-your-key-here')
        self.api_base = getattr(settings, 'LLM_API_BASE', 'https://api1.147ai.com/v1')
        self.model = getattr(settings, 'LLM_MODEL', 'deepseek-chat')
        
        # Gemini 配置
        self.gemini_key = getattr(settings, 'GEMINI_API_KEY', self.api_key)
        self.gemini_base = getattr(settings, 'GEMINI_API_BASE', 'api1.147ai.com')
        self.gemini_model = getattr(settings, 'GEMINI_MODEL', 'gemini-2.5-flash-image-preview')

    def generate_image_with_gemini(self, prompt):
        """
        调用 Gemini API 根据提示词生成图片
        """
        import http.client
        import json
        
        # 核心：确保 gemini_base 不包含协议头
        base_url = self.gemini_base.replace('https://', '').replace('http://', '').split('/')[0]
        
        conn = http.client.HTTPSConnection(base_url)
        payload = json.dumps({
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {
                    "aspectRatio": "16:9",
                    "imageSize": "2K"
                }
            }
        })
        
        headers = {
            'Authorization': f'Bearer {self.gemini_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            # 使用 v1beta 接口
            endpoint = f"/v1beta/models/{self.gemini_model}:generateContent"
            conn.request("POST", endpoint, payload, headers)
            res = conn.getresponse()
            data = res.read().decode("utf-8")
            
            # 如果状态码不是 200，打印并返回
            if res.status != 200:
                print(f"Gemini API Http Error {res.status}: {data}")
                return None

            # 解析响应
            response_json = json.loads(data)
            
            # 调试日志
            if "error" in response_json:
                print(f"Gemini API Payload Error: {response_json['error']}")
                return None

            # 终极健壮提取：遍历所有可能的路径
            image_b64 = None
            try:
                candidates = response_json.get('candidates', [])
                if candidates and len(candidates) > 0:
                    parts = candidates[0].get('content', {}).get('parts', [])
                    for part in parts:
                        if 'inlineData' in part:
                            image_b64 = part['inlineData'].get('data')
                            break
            except (KeyError, IndexError, TypeError) as e:
                print(f"Gemini 结构解析失败: {e}, 原始数据摘要: {data[:200]}")
            
            if not image_b64:
                # 尝试另一种常见的转发层结构
                try:
                    image_b64 = response_json.get('image_b64') or response_json.get('data')
                except:
                    pass
                
            return image_b64
        except Exception as e:
            print(f"Gemini 图像生成捕获异常: {e}")
            return None
        finally:
            conn.close()

    def generate_explanation(self, user, recommended_movies, mood=None):
        """
        基于用户信息、历史评分、推荐列表和当前心情生成解释并进行重排序
        """
        if not user.is_authenticated:
            return "登录后可查看基于大模型的深度推荐分析。", recommended_movies

        # 1. 获取用户历史高分电影（最近5部评分 >= 4的）
        from .models import UserAction
        past_actions = UserAction.objects.filter(
            user=user, 
            action_type='score', 
            score__gte=4
        ).select_related('movie').order_by('-id')[:5]
        
        past_movies_str = ", ".join([f"《{a.movie.title}》({a.movie.type})" for a in past_actions]) if past_actions else "暂无记录"

        # 2. 构造候选电影列表（DeepFM 排序的前 20 部）
        candidate_movies = recommended_movies[:20]
        movie_list_str = "\n".join([f"{i+1}. {m.title} (类型: {m.type}, 简介: {m.summary[:50] if m.summary else '暂无'})" for i, m in enumerate(candidate_movies)])
        
        # 3. 构造增强版 Prompt
        mood_str = f"用户当前的心情/需求是：'{mood}'" if mood else "用户目前没有表达特定的心情，请根据其画像和历史进行推荐。"
        
        prompt = f"""
你是一个资深的电影推荐专家。你的任务是根据用户的画像、历史偏好以及当前的心情，从 DeepFM 算法预选出的 20 部电影中，精选出最匹配的 10 部并重新排序。

### 用户画像：
- 性别: {user.get_sex_display()}
- 年龄层: {user.get_age_display()}
- 职业: {user.get_occupation_display()}

### 历史偏好（高分电影）：
{past_movies_str}

### 当前心境：
{mood_str}

### 待选电影（DeepFM 预选 Top 20）：
{movie_list_str}

### 任务要求：
1. **重排序**：从 20 部中选出 10 部最合适的，按推荐度从高到低排序。
2. **生成解释**：写一段约 150 字的推荐语。解释要结合用户的心情（如果有）、职业身份和历史偏好。语气要亲切、专业。
3. **输出格式**：必须严格按照以下 JSON 格式输出，不要包含任何多余的文字：
{{
  "reranked_ids": [电影标题1, 电影标题2, ...],
  "explanation": "你的推荐语..."
}}
注意：reranked_ids 数组中请直接填写电影的“完整标题”，必须与待选列表中一致。
"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个高度智能的电影推荐重排序引擎，只输出 JSON 格式。"},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"}, # 确保输出 JSON
            "temperature": 0.3 # 降低随机性
        }

        try:
            response = requests.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                data=json.dumps(data),
                timeout=25
            )
            response.raise_for_status()
            result = response.json()
            
            choices = result.get('choices')
            if not choices or not isinstance(choices, list) or len(choices) == 0:
                raise ValueError(f"DeepSeek 响应异常: {result}")
                
            content = choices[0].get('message', {}).get('content')
            if not content:
                raise ValueError("DeepSeek 未返回内容")
            
            # 解析 JSON
            parsed_data = json.loads(content)
            reranked_titles = parsed_data.get('reranked_ids', [])
            explanation = parsed_data.get('explanation', '为您挑选了最符合您当前心境的电影。')

            # 根据重排序后的标题重新构建电影列表
            final_movies = []
            movie_map = {m.title: m for m in recommended_movies}
            
            # 先放 LLM 选出的 10 部
            for title in reranked_titles:
                if title in movie_map:
                    final_movies.append(movie_map[title])
            
            # 补齐剩下的（保持 DeepFM 的原始顺序，排除已选中的）
            selected_ids = {m.id for m in final_movies}
            for m in recommended_movies:
                if m.id not in selected_ids:
                    final_movies.append(m)

            return explanation.strip(), final_movies

        except Exception as e:
            print(f"LLM 增强推荐失败: {e}")
            # 降级处理：返回原始列表 and 默认解释
            return "根据您的偏好，DeepFM 算法为您推荐了以下内容。", recommended_movies

    def generate_movie_analysis(self, movie):
        """
        生成电影的深度背景与感受分析（不剧透）
        """
        prompt = f"""
你是一个资深的电影美学专家和文化历史学者。请对电影《{movie.title}》进行深度解析。

### 电影信息：
- 标题: {movie.title}
- 类型: {movie.type}
- 地区: {movie.regions}
- 简介: {movie.summary}

### 任务要求：
1. **创作背景**: 简述该片的导演风格、拍摄背后的时代背景或技术创新。
2. **情感与内核**: 探讨电影想要传达的核心价值观或带给观众的心理感受。
3. **深度分析**: 
   - 分析该片在同类型电影中的艺术地位。
   - 提供一个独特的观影视角（例如：关注其构图、配乐或某个非关键情节的隐喻）。
4. **绝对约束**: **严禁剧透！** 不要提及任何关键剧情转折、结局或角色命运。
5. **篇幅**: 300字左右。

请以专业、优雅且富有感染力的语言书写。
"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个严谨的电影学者，擅长进行不剧透的深度艺术分析。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.5
        }

        try:
            response = requests.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                data=json.dumps(data),
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            
            choices = result.get('choices')
            if not choices or not isinstance(choices, list) or len(choices) == 0:
                raise ValueError(f"DeepSeek 响应异常: {result}")
                
            content = choices[0].get('message', {}).get('content')
            if not content:
                raise ValueError("DeepSeek 未返回内容")
                
            return content.strip()
        except Exception as e:
            print(f"LLM 电影深度分析失败: {e}")
            return f"暂时无法获取《{movie.title}》的深度分析。这是一部非常经典的{movie.type}片，建议您亲自观赏体验。"

    def generate_visual_kit(self, movie):
        """
        简化流程：直接使用电影名构造 Prompt 并调用 Gemini 生成壁纸，跳过 DeepSeek 以保证稳定性
        """
        # 直接构造高质量的电影壁纸 Prompt
        wallpaper_prompt = f"Cinematic 4K wallpaper for the movie '{movie.title}', movie atmosphere, high quality, 16:9 aspect ratio, professional lighting, artistic composition, no text."
        concept = f"基于电影《{movie.title}》的核心氛围，利用 Gemini 实时渲染的高清艺术壁纸。"

        try:
            # 直接调用 Gemini 生成图片
            image_b64 = self.generate_image_with_gemini(wallpaper_prompt)

            return {
                "concept": concept,
                "prompt": wallpaper_prompt,
                "image_b64": image_b64
            }
                
        except Exception as e:
            print(f"视觉素材生成失败: {e}")
            return {
                "concept": "基于电影美学的氛围设计",
                "prompt": wallpaper_prompt,
                "image_b64": None,
                "error": str(e)
            }

# 全局单例
llm_service = LLMService()
