import random
from django.shortcuts import render
from django import forms
from django.contrib.auth import authenticate
from django.forms import fields
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from django.http import JsonResponse, HttpResponseRedirect, HttpResponse
from django.contrib import messages

from .models import Movie, UserInfo, UserAction
from .recommender import recommender
from django.db.models import Q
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

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("您输入的密码不一致，请重新输入！")
        return password2


def register(request):
    movie_tags = ['动作', '喜剧', '爱情', '科幻', '悬疑', '恐怖', '动画', '战争', '犯罪', '剧情']
    if request.method == "GET":
        return render(request, "register.html", {"movie_tags": movie_tags})

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]
            email = form.cleaned_data["email"]
            fav_types = ",".join(request.POST.getlist("fav_types"))

            if UserInfo.objects.filter(username=username).exists():
                messages.error(request, "您输入的用户名已存在！")
                return render(request, "register.html", {"form": form, "movie_tags": movie_tags})

            if UserInfo.objects.filter(email=email).exists():
                messages.error(request, "您输入的邮箱已经被注册过！")
                return render(request, "register.html", {"form": form, "movie_tags": movie_tags})

            user_ID = datetime.now().strftime("%Y%m%d%H%M%S") + str(random.randint(1000, 9999))
            UserInfo.objects.create_user(
                username=username,
                password=password,
                email=email,
                user_ID=user_ID,
                nickname=username,  
                fav_types=fav_types
            )

            messages.success(request, "注册成功，请登录！")
            return redirect("login")
        else:
            # 如果表单验证失败，将错误信息通过 messages 传回或直接在模板显示
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
            return render(request, "register.html", {"form": form, "movie_tags": movie_tags})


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
        # 暂时是高分且有一定随机性的组合
        movies = Movie.objects.filter(score__gte=8.0).order_by('?')[:50]
        title = "个性化推荐榜"
        icon = "fa-magic"
    else: # hot
        movies = Movie.objects.order_by('-score')[:50]
        title = "热度评分榜"
        icon = "fa-fire"
        
    context = {
        'movies': movies,
        'rank_title': title,
        'rank_icon': icon,
        'rank_type': rank_type,
    }
    return render(request, 'rankings.html', context)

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
    movie = Movie.objects.get(id=movie_id)
    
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
