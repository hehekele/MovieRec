import random
import json
from django.shortcuts import render, get_object_or_404
from django import forms
from django.contrib.auth import authenticate
from django.forms import fields
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from django.http import JsonResponse, HttpResponseRedirect, HttpResponse
from django.contrib import messages

from .models import Movie, UserInfo, UserAction
from .recommender import recommender
from .llm_service import llm_service
from django.db.models import Q, Count, Avg
from datetime import datetime
from django.core.exceptions import ValidationError

# Create your views here.
class LoginForm(forms.Form):
    username = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "用户名不可以为空！",
            "min_length": "用户名不能低于3位！",
            "max_length": "用户名不能超过18位！"
        }
    )

    password = fields.CharField(
        required=True,
        error_messages={
            "required": "密码不可以空",
        }
    )


def login_user(request):
    if request.method == "GET":
        return render(request, 'login.html')

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return redirect('front_index')
            else:
                messages.error(request, "用户名或密码错误")
                return render(request, 'login.html', {"form": form})
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
            return render(request, 'login.html', {"form": form})


class RegisterForm(forms.Form):
    username = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "用户名不可以为空！",
            "min_length": "用户名不能低于3位！",
            "max_length": "用户名不能超过18位！"
        }
    )

    password1 = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "密码不可以空",
            "min_length": "密码不能低于3位！",
            "max_length": "密码不能超过18位！"
        }
    )

    password2 = fields.CharField(required=False)

    email = fields.EmailField(
        required=True,
        error_messages={
            "required": "邮箱不可以为空！"
        }
    )

    sex = fields.ChoiceField(choices=UserInfo.sex_choice, label="性别")
    age = fields.ChoiceField(choices=UserInfo.AGE_CHOICES, label="年龄段")
    occupation = fields.ChoiceField(choices=UserInfo.OCCUPATION_CHOICES, label="职业")

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("您输入的密码不一致，请重新输入！")
        return password2


def register(request):
    movie_tags = ['动作', '喜剧', '爱情', '科幻', '悬疑', '恐怖', '动画', '战争', '犯罪', '剧情']
    context = {
        "movie_tags": movie_tags,
        "sex_choices": UserInfo.sex_choice,
        "age_choices": UserInfo.AGE_CHOICES,
        "occupation_choices": UserInfo.OCCUPATION_CHOICES
    }
    if request.method == "GET":
        return render(request, "register.html", context)

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]
            email = form.cleaned_data["email"]
            sex = form.cleaned_data["sex"]
            age = form.cleaned_data["age"]
            occupation = form.cleaned_data["occupation"]
            fav_types = ",".join(request.POST.getlist("fav_types"))

            if UserInfo.objects.filter(username=username).exists():
                messages.error(request, "您输入的用户名已存在！")
                context["form"] = form
                return render(request, "register.html", context)

            if UserInfo.objects.filter(email=email).exists():
                messages.error(request, "您输入的邮箱已经被注册过！")
                context["form"] = form
                return render(request, "register.html", context)

            user_ID = datetime.now().strftime("%Y%m%d%H%M%S") + str(random.randint(1000, 9999))
            UserInfo.objects.create_user(
                username=username,
                password=password,
                email=email,
                user_ID=user_ID,
                nickname=username,  
                fav_types=fav_types,
                sex=sex,
                age=age,
                occupation=occupation
            )

            messages.success(request, "注册成功，请登录！")
            return redirect("login")
        else:
            # 如果表单验证失败，将错误信息通过 messages 传回或直接在模板显示
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
            context["form"] = form
            return render(request, "register.html", context)


def logout_user(request):
    logout(request)
    return redirect("front_index")

def front_index(request):
    # 1. 热门电影 (评分最高)
    hot_movies = Movie.objects.order_by('-score')[:8]
    # 2. 最新电影 (日期最近)
    new_movies = Movie.objects.order_by('-date')[:8]
    # 3. 混合推荐入口
    rec_movies, strategy = recommender.get_hybrid_recommendations(request.user, top_k=8)
    
    context = {
        'hot_movies': hot_movies,
        'new_movies': new_movies,
        'rec_movies': rec_movies,
        'recommend_strategy': strategy, 
    }
    return render(request, 'index.html', context)

def movie_rankings(request):
    rank_type = request.GET.get('type', 'hot')
    
    if rank_type == 'new':
        movies = Movie.objects.order_by('-date')[:50]
        title = "最新上映榜"
        icon = "fa-clock"
    elif rank_type == 'recommend':
        # 获取心情输入
        user_mood = request.POST.get('mood') if request.method == 'POST' else None
        
        # 调用推荐引擎获取个性化列表 (50条)
        movies, strategy = recommender.get_hybrid_recommendations(request.user, top_k=50)
        title = "个性化推荐榜"
        icon = "fa-magic"
        recommend_strategy = strategy
        
        # 调用大模型生成可解释推荐 + 重排序
        if request.user.is_authenticated and strategy == "DeepFM 智能推荐":
            llm_explanation, movies = llm_service.generate_explanation(request.user, movies, mood=user_mood)
        else:
            llm_explanation = None
        
        # 为排行榜生成简单的可视化数据 (前20部电影类型分布)
        rec_genre_dist = {}
        for m in movies[:20]:
            genres = m.type.split('|') if m.type else ['未知']
            for g in genres:
                rec_genre_dist[g] = rec_genre_dist.get(g, 0) + 1
        rec_genre_json = json.dumps([{"name": k, "value": v} for k, v in rec_genre_dist.items()])
    else: # hot
        movies = Movie.objects.order_by('-score')[:50]
        title = "热度评分榜"
        icon = "fa-fire"
        
    context = {
        'movies': movies,
        'rank_title': title,
        'rank_icon': icon,
        'rank_type': rank_type,
        'recommend_strategy': recommend_strategy if rank_type == 'recommend' else None,
        'llm_explanation': llm_explanation if rank_type == 'recommend' else None,
        'user_mood': user_mood if rank_type == 'recommend' else None,
        'rec_genre_json': rec_genre_json if rank_type == 'recommend' else None,
    }
    return render(request, 'rankings.html', context)

def data_dashboard(request):
    """
    数据可视化仪表盘
    """
    if not request.user.is_authenticated:
        messages.warning(request, "请先登录以查看个性化分析图表")
        return redirect('login')

    # 1. 用户偏好维度分析 (雷达图)
    # 获取用户评过分的电影类型分布
    user_actions = UserAction.objects.filter(user=request.user, action_type='score').select_related('movie')
    genre_scores = {}
    for action in user_actions:
        genres = action.movie.type.split('|') if action.movie.type else ['未知']
        for g in genres:
            genre_scores[g] = genre_scores.get(g, 0) + action.score
    
    # 转换为 ECharts 格式
    sorted_genres = sorted(genre_scores.items(), key=lambda x: x[1], reverse=True)[:6]
    radar_indicator = [{"name": g, "max": 25} for g, s in sorted_genres] # 假设单项最高 25 分
    radar_data = [s for g, s in sorted_genres]

    # 2. 个性化推荐结果分析 (饼图)
    # 获取 DeepFM 推荐的前 20 部电影的类型分布
    rec_movies, _ = recommender.get_hybrid_recommendations(request.user, top_k=20)
    rec_genre_dist = {}
    for m in rec_movies:
        genres = m.type.split('|') if m.type else ['未知']
        for g in genres:
            rec_genre_dist[g] = rec_genre_dist.get(g, 0) + 1
    
    pie_data = [{"name": k, "value": v} for k, v in rec_genre_dist.items()]

    # 3. 全站评分分布 (柱状图)
    rating_dist = UserAction.objects.filter(action_type='score').values('score').annotate(count=Count('id')).order_by('score')
    bar_labels = [str(item['score']) for item in rating_dist]
    bar_values = [item['count'] for item in rating_dist]

    context = {
        'radar_indicator': json.dumps(radar_indicator),
        'radar_data': json.dumps(radar_data),
        'pie_data': json.dumps(pie_data),
        'bar_labels': json.dumps(bar_labels),
        'bar_values': json.dumps(bar_values),
    }
    return render(request, 'dashboard.html', context)

def movie_ai_analysis(request, movie_id):
    """
    API: 获取电影的 AI 深度分析
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': '请先登录'}, status=403)
    
    movie = get_object_or_404(Movie, id=movie_id)
    try:
        analysis = llm_service.generate_movie_analysis(movie)
        return JsonResponse({
            'title': movie.title,
            'analysis': analysis
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def movie_visual_kit(request, movie_id):
    """
    API: 获取电影的社交素材包（头像/壁纸提示词）
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': '请先登录'}, status=403)
    
    movie = get_object_or_404(Movie, id=movie_id)
    try:
        visual_data = llm_service.generate_visual_kit(movie)
        return JsonResponse(visual_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

from django.core.paginator import Paginator
from django.db.models import Q

def movie_list(request):
    search_query = request.GET.get('q', '')
    movie_type = request.GET.get('type', '')
    
    movies = Movie.objects.all()
    
    if search_query:
        movies = movies.filter(Q(title__icontains=search_query) | Q(actors__icontains=search_query))
    
    if movie_type:
        movies = movies.filter(type__icontains=movie_type)
    
    # 获取所有类型用于筛选菜单
    all_types = ['剧情', '喜剧', '动作', '爱情', '科幻', '动画', '悬疑', '惊悚', '恐怖', '纪录片']
    
    paginator = Paginator(movies, 20) # 每页20部
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'movie_type': movie_type,
        'all_types': all_types,
    }
    return render(request, 'movie_list.html', context)

def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    # 这里现在只记录了点击行为，后续可以扩展为其他行为（如收藏、评分等）
    # 记录用户点击行为
    if request.user.is_authenticated:
        UserAction.objects.create(
            user=request.user,
            movie=movie,
            action_type='click'
        )
    
    # 相关推荐 (基于内容的推荐)
    related_movies = recommender.get_content_recommendations(movie.id, top_k=6)
    
    context = {
        'movie': movie,
        'related_movies': related_movies,
    }
    return render(request, 'movie_detail.html', context)
