from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.http import require_POST
import json

from .models import FAQCategory, FAQArticle, ArticleFeedback


@login_required
def help_index(request):
    """Main Help Center landing page."""
    query = request.GET.get('q', '').strip()
    categories = FAQCategory.objects.filter(is_active=True).prefetch_related('articles')

    search_results = []
    if query:
        search_results = FAQArticle.objects.filter(
            is_published=True
        ).filter(
            Q(title__icontains=query) |
            Q(short_answer__icontains=query) |
            Q(content__icontains=query) |
            Q(category__name__icontains=query)
        ).select_related('category')[:30]

    featured = FAQArticle.objects.filter(is_published=True, is_featured=True).select_related('category')[:8]
    total_articles = FAQArticle.objects.filter(is_published=True).count()

    return render(request, 'help_center/index.html', {
        'categories': categories,
        'featured': featured,
        'search_results': search_results,
        'query': query,
        'total_articles': total_articles,
    })


@login_required
def category_view(request, slug):
    """All articles within a category."""
    category = get_object_or_404(FAQCategory, slug=slug, is_active=True)
    articles = FAQArticle.objects.filter(
        category=category, is_published=True
    ).order_by('order', 'title')

    query = request.GET.get('q', '').strip()
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(short_answer__icontains=query)
        )

    all_categories = FAQCategory.objects.filter(is_active=True)

    return render(request, 'help_center/category.html', {
        'category': category,
        'articles': articles,
        'all_categories': all_categories,
        'query': query,
    })


@login_required
def article_view(request, slug):
    """Single article detail page."""
    article = get_object_or_404(FAQArticle, slug=slug, is_published=True)

    # Increment view count
    FAQArticle.objects.filter(pk=article.pk).update(view_count=article.view_count + 1)

    # Related articles (same category, excluding current)
    related = FAQArticle.objects.filter(
        category=article.category, is_published=True
    ).exclude(pk=article.pk).order_by('order')[:5]

    # Check if user already gave feedback
    user_feedback = None
    if request.user.is_authenticated:
        fb = ArticleFeedback.objects.filter(article=article, user=request.user).first()
        if fb:
            user_feedback = 'helpful' if fb.helpful else 'not_helpful'

    helpful_count     = article.feedback.filter(helpful=True).count()
    not_helpful_count = article.feedback.filter(helpful=False).count()
    all_categories    = FAQCategory.objects.filter(is_active=True)

    return render(request, 'help_center/article.html', {
        'article': article,
        'related': related,
        'user_feedback': user_feedback,
        'helpful_count': helpful_count,
        'not_helpful_count': not_helpful_count,
        'all_categories': all_categories,
    })


@login_required
@require_POST
def article_feedback(request, slug):
    """AJAX endpoint to submit helpful/not helpful feedback."""
    article = get_object_or_404(FAQArticle, slug=slug, is_published=True)
    try:
        body = json.loads(request.body)
        helpful = body.get('helpful', True)
    except Exception:
        return JsonResponse({'success': False}, status=400)

    ArticleFeedback.objects.update_or_create(
        article=article, user=request.user,
        defaults={'helpful': helpful}
    )
    helpful_count     = article.feedback.filter(helpful=True).count()
    not_helpful_count = article.feedback.filter(helpful=False).count()
    return JsonResponse({
        'success': True,
        'helpful_count': helpful_count,
        'not_helpful_count': not_helpful_count,
    })


@login_required
def search_ajax(request):
    """AJAX live search endpoint."""
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    results = FAQArticle.objects.filter(
        is_published=True
    ).filter(
        Q(title__icontains=q) | Q(short_answer__icontains=q)
    ).select_related('category')[:8]

    data = [{
        'title': a.title,
        'short_answer': a.short_answer[:100],
        'category': a.category.name,
        'url': f'/help-center/article/{a.slug}/',
    } for a in results]

    return JsonResponse({'results': data})
