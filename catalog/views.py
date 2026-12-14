from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count,Q
from django.db.models.deletion import ProtectedError
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.shortcuts import render,get_object_or_404,redirect
from django.views.decorators.http import require_POST
from accounts.permissions import store_admin_required
from .models import Product,Review
from shopping.models import CartItem,Wishlist
from sales.models import Order
CATEGORY_BLURBS={'iphone':'Pro cameras, titanium design and the fastest chips in a smartphone.','macbook':'Powerful, thin and light laptops with all-day battery life.','tablets':'iPad for work, creativity and entertainment, anywhere.','earbuds':'AirPods with rich sound, noise cancellation and seamless pairing.','chargers':'Power adapters, MagSafe chargers and cables to keep you going.'}
CATEGORY_CSS={'iphone':'iphone.css','macbook':'macbook.css','tablets':'tablet.css','earbuds':'earbuds.css','chargers':'charger.css'}
CATEGORY_ORDER=[c[0] for c in Product.CATEGORIES]
TILE_BLURBS={'iphone':'Pro cameras. Titanium. Fast.','macbook':'Powerful laptops for everyone.','tablets':'iPad for work, play and art.','earbuds':'AirPods with rich sound.','chargers':'Adapters, MagSafe and cables.'}

@login_required
def dashboard(request):
    counts={r['category']:r['n'] for r in Product.objects.values('category').annotate(n=Count('id'))}
    tiles=[{'key':key,'label':label,'blurb':TILE_BLURBS[key],'count':counts.get(key,0)} for key,label in Product.CATEGORIES]
    q=request.GET.get('q','').strip()
    results=None
    if q:
        found=Product.objects.filter(Q(name__icontains=q)|Q(series__icontains=q)|Q(variant__icontains=q)).order_by('-series','id')
        results=sorted(found,key=lambda p:CATEGORY_ORDER.index(p.category))  # category ki tarteeb, andar series DESC
        labels=dict(Product.CATEGORIES)
        for p in results: p.category_label=labels[p.category]
    context={
        'total':Product.objects.count(),
        'in_stock':Product.objects.filter(stock__gt=0,status='available').count(),
        'category_count':len(counts),
        'tiles':tiles,'query':q,'results':results,
    }
    return render(request,'catalog/dashboard.html',context)

def product_list(request,category):
    valid=[x[0] for x in Product.CATEGORIES]
    if category not in valid: return redirect('catalog:dashboard')
    qs=Product.objects.filter(category=category).order_by('-series','id')
    q=request.GET.get('q','').strip()
    if q: qs=qs.filter(Q(name__icontains=q)|Q(series__icontains=q)|Q(variant__icontains=q)|Q(description__icontains=q))
    fav_ids=set(Wishlist.objects.filter(user=request.user).values_list('product_id',flat=True)) if request.user.is_authenticated else set()
    return render(request,'catalog/product_list.html',{'fav_ids':fav_ids,'products':qs,'category':category,'category_label':dict(Product.CATEGORIES).get(category),'query':q,'category_css':'css/'+CATEGORY_CSS[category],'category_blurb':CATEGORY_BLURBS[category]})

def product_detail(request,pk):
    product=get_object_or_404(Product,pk=pk)
    if request.method=='POST':
        if not request.user.is_authenticated: return redirect('accounts:login')
        try: rating=int(request.POST.get('rating',5))
        except (TypeError,ValueError): rating=0
        comment=request.POST.get('comment','').strip()
        if 1<=rating<=5: Review.objects.update_or_create(user=request.user,product=product,defaults={'rating':rating,'comment':comment}); messages.success(request,'Review saved.')
        else: messages.error(request,'Rating must be between 1 and 5.')
        return redirect('catalog:detail',pk=pk)
    return render(request,'catalog/detail.html',{'product':product})

def _to_int(value,minimum=0):
    """Text ko int banao; galat ho ya minimum se chhota ho to None."""
    try: n=int(str(value).strip())
    except (TypeError,ValueError): return None
    return n if n>=minimum else None

@store_admin_required
def admin_dashboard(request):
    from django.contrib.auth import get_user_model
    User=get_user_model()
    context={'users':User.objects.all().order_by('-date_joined'),'products':Product.objects.all(),'orders':Order.objects.select_related('user').order_by('-created_at'),'user_count':User.objects.count(),'product_count':Product.objects.count(),'order_count':Order.objects.count(),'admin_count':User.objects.filter(is_staff=True).count(),'categories':Product.CATEGORIES,'order_statuses':Order.STATUSES}
    return render(request,'catalog/admin_dashboard.html',context)

@store_admin_required
@require_POST
def admin_product_save(request):
    f=request.POST
    category=f.get('category','')
    series=f.get('series','').strip()
    name=f.get('name','').strip()
    variant=f.get('variant','').strip()
    description=f.get('description','').strip()
    image=f.get('image','').strip()
    status=f.get('status','available')
    price=_to_int(f.get('price'))
    stock=_to_int(f.get('stock'))
    raw_id=f.get('product_id','').strip()

    error=None
    if category not in dict(Product.CATEGORIES): error='Invalid category.'
    elif not series or len(series)>100: error='Series is required (maximum 100 characters).'
    elif not name or len(name)>150: error='Name is required (maximum 150 characters).'
    elif len(variant)>150: error='Variant is too long (maximum 150 characters).'
    elif len(description)>2000: error='Description is too long (maximum 2000 characters).'
    elif price is None: error='Price must be a whole number (0 or more).'
    elif stock is None: error='Stock must be a whole number (0 or more).'
    elif status not in dict(Product.STATUSES): error='Invalid status.'
    elif image:
        try: URLValidator(schemes=['http','https'])(image)
        except ValidationError: error='Image link must be a valid http/https URL.'
        if len(image)>1000: error='Image link is too long.'
    product_id=None
    if not error and raw_id:
        product_id=_to_int(raw_id,1)
        if product_id is None: error='Product ID must be a positive number.'
    if error:
        messages.error(request,error)
        return redirect('catalog:admin')

    product=get_object_or_404(Product,pk=product_id) if product_id else Product()
    product.category=category; product.series=series; product.name=name
    product.variant=variant or None; product.description=description; product.image=image
    product.price=price; product.stock=stock; product.status=status
    product.save()
    messages.success(request,'Product saved.')
    return redirect('catalog:admin')

@store_admin_required
@require_POST
def admin_product_delete(request,pk):
    try:
        Product.objects.filter(pk=pk).delete(); messages.success(request,'Product deleted.')
    except ProtectedError:
        messages.error(request,'This product is part of an existing order and cannot be deleted.')
    return redirect('catalog:admin')

@store_admin_required
@require_POST
def admin_user_delete(request,pk):
    from django.contrib.auth import get_user_model
    User=get_user_model()
    target=get_object_or_404(User,pk=pk)
    if target.pk==request.user.pk or target.is_superuser:
        messages.error(request,'You cannot delete your own account or a superuser.')
    else:
        try:
            target.delete(); messages.success(request,'User account deleted.')
        except ProtectedError:
            messages.error(request,'This user has order history and cannot be deleted. Keep the account for order records.')
    return redirect('catalog:admin')